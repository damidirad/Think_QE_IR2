"""Per-query stopping policies for ThinkQE's expansion rounds."""

import json
import math
import struct
from functools import lru_cache
from itertools import islice
from pathlib import Path

import numpy as np


TOP_K = 10
EMBEDDING_BATCH_SIZE = 16
EMBEDDING_MAX_CHARS = 8000
DEFAULT_EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-0.6B"
DEFAULT_THRESHOLDS = {
    "ranking-convergence": 0.8,
    "semantic-novelty": 0.15,
    "lexical-information-gain": 0.1,
}


def jaccard(previous, current):
    union = previous | current
    return len(previous & current) / len(union) if union else 1.0


def semantic_novelty(new_documents, history, vectors):
    if not new_documents:
        return 0.0
    if not history:
        return None
    new_vectors = np.stack([vectors[docid] for docid in sorted(new_documents)])
    old_vectors = np.stack([vectors[docid] for docid in sorted(history)])
    similarities = np.clip(new_vectors @ old_vectors.T, -1, 1)
    return float(np.mean(1 - similarities.max(axis=1)))


def score_semantic_novelty(current, history, embeddings, document_text=None):
    novel = {qid: docs - history[qid] for qid, docs in current.items()}
    needed = set()
    for qid, docs in novel.items():
        if docs and history[qid]:
            needed.update(docs | history[qid])
    embeddings.load(needed, document_text)
    return {qid: semantic_novelty(docs, history[qid], embeddings.vectors)
            for qid, docs in novel.items()}


def lexical_information_gain(current, history, idf):
    weights = {term: idf(term) for term in current}
    total = math.fsum(weights.values())
    return math.fsum(weights[term] for term in current - history) / total if total else 0.0


class LocalQwenEncoder:
    """Embed evidence with an offline Qwen3 checkpoint on the allocated GPU."""

    def __init__(self, model):
        import torch
        from transformers import AutoModel, AutoTokenizer
        from transformers import __version__ as transformers_version
        from packaging.version import Version

        if not torch.cuda.is_available():
            raise RuntimeError("Semantic novelty requires a CUDA GPU. Use the Snellius launcher to submit the job.")
        if Version(transformers_version) < Version("4.51.0"):
            raise RuntimeError("Qwen3 embeddings require Transformers >= 4.51. "
                               "For uv on Snellius, run bash snellius/setup_qwen_embeddings.sh --uv.")
        self.torch = torch
        self.device = torch.device("cuda")
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model, padding_side="left", local_files_only=True)
            self.model = AutoModel.from_pretrained(
                model, local_files_only=True, use_safetensors=True, torch_dtype=dtype,
                attn_implementation="sdpa",
            ).to(self.device).eval()
        except OSError as exc:
            raise RuntimeError(f"Could not load the local embedding checkpoint {model!r}. "
                               "Run snellius/setup_qwen_embeddings.sh with the same model ID, "
                               "or set --embedding-model to a local checkpoint directory.") from exc
        print(f"Semantic novelty encoder: {model} on {torch.cuda.get_device_name(self.device)} ({dtype})")

    def encode(self, texts):
        # Qwen's document encoder pools the last nonpadding token. With left padding
        # that token is the final position for every document in the batch.
        inputs = self.tokenizer(texts, padding=True, truncation=True, max_length=8192,
                                return_tensors="pt").to(self.device)
        with self.torch.inference_mode():
            states = self.model(**inputs, use_cache=False).last_hidden_state
            return states[:, -1, :].float().cpu().numpy()


class EvidenceEmbeddings:
    """Cache normalized vectors by document ID for the duration of a run."""

    def __init__(self, encoder=None, index=None):
        self.encoder = encoder
        self.index = index
        self.vectors = {}

    def load(self, docids, document_text):
        remaining = iter(sorted(docids - self.vectors.keys()))
        while batch := list(islice(remaining, EMBEDDING_BATCH_SIZE)):
            if self.index is not None:
                matrix = self.index.read(batch)
            else:
                texts = [document_text(docid).strip()[:EMBEDDING_MAX_CHARS] for docid in batch]
                if not all(texts):
                    raise ValueError("Semantic novelty requires nonempty text for each embedded document")
                matrix = np.asarray(self.encoder.encode(texts), dtype=np.float32)
            if matrix.ndim != 2 or matrix.shape[0] != len(batch):
                raise ValueError("The local encoder did not return one vector per document")
            norms = np.linalg.norm(matrix, axis=1, keepdims=True)
            if not np.isfinite(norms).all() or (norms == 0).any():
                raise ValueError("The local encoder returned an invalid vector")
            if self.vectors and matrix.shape[1] != len(next(iter(self.vectors.values()))):
                raise ValueError("The local encoder returned inconsistent vector dimensions")
            self.vectors.update(zip(batch, matrix / norms))


class FlatPassageIndex:
    """Read selected rows of a standard little-endian FAISS IndexFlatIP."""

    HEADER = struct.Struct("<4siq16x?iQ")

    def __init__(self, directory):
        directory = Path(directory)
        path = directory / "index"
        with path.open("rb") as stream:
            header = stream.read(self.HEADER.size)
        if len(header) != self.HEADER.size:
            raise ValueError(f"Incomplete FAISS header in {path}")
        magic, dimension, rows, trained, metric, elements = self.HEADER.unpack(header)
        if (magic != b"IxFI" or not trained or metric != 0 or dimension <= 0 or rows <= 0
                or elements != rows * dimension or path.stat().st_size != self.HEADER.size + 4 * elements):
            raise ValueError(f"Expected a complete float32 FAISS IndexFlatIP in {path}")
        self.rows = {}
        row = 0
        with (directory / "docid").open(encoding="utf-8") as stream:
            for row, line in enumerate(stream, start=1):
                # BRIGHT's BM25 preparation replaces spaces and keeps the first matching ID.
                self.rows.setdefault(line.rstrip("\r\n").replace(" ", "_"), row - 1)
        if row != rows:
            raise ValueError(f"FAISS vector count and docid rows differ in {directory}")
        self.matrix = np.memmap(path, dtype="<f4", mode="r", offset=self.HEADER.size, shape=(rows, dimension))

    def read(self, docids):
        try:
            rows = [self.rows[docid] for docid in docids]
        except KeyError as exc:
            raise ValueError(f"No prebuilt embedding for passage ID {exc.args[0]!r}") from exc
        return self.matrix[rows]


class LexicalCorpus:
    """Use the English analyzer and contents-field statistics of the BM25 index."""

    def __init__(self, index_dir):
        from pyserini.index.lucene import IndexReader
        from pyserini.pyclass import autoclass

        self.index = IndexReader(index_dir)
        self.term = autoclass("org.apache.lucene.index.Term")
        self.document_count = self.index.reader.getDocCount("contents")
        if self.document_count <= 0:
            raise ValueError("Lexical information gain requires an indexed contents field")
        self.idf = lru_cache(maxsize=65536)(self.idf)

    def vocabulary(self, text):
        return set(self.index.analyze(text))

    def idf(self, term):
        # Already analyzed. Look up the term directly so stemming is applied only once.
        df = self.index.reader.docFreq(self.term("contents", term))
        if df == 0:
            return 0.0
        return math.log1p((self.document_count - df + 0.5) / (df + 0.5))


class AdaptiveStopping:
    @staticmethod
    def add_arguments(parser):
        parser.set_defaults(generation_model="litellm/Qwen3.6", expansion_method="thinkqe")
        parser.add_argument("--early-stopping", required=True, choices=DEFAULT_THRESHOLDS,
                            help="Per-query stopping strategy")
        parser.add_argument("--stopping-threshold", type=float,
                            help="Jaccard minimum or novelty/gain maximum (defaults: 0.8, 0.15, 0.1)")
        parser.add_argument("--embedding-model", default=DEFAULT_EMBEDDING_MODEL,
                            help="Cached Hugging Face model ID or local Qwen checkpoint directory")
        parser.add_argument("--embedding-index",
                            help="Directory holding a prebuilt FAISS index, docid map, and source.json")

    @staticmethod
    def validate(parser, args):
        if args.embedding_index:
            if args.early_stopping != "semantic-novelty":
                parser.error("--embedding-index requires semantic-novelty")
            directory = Path(args.embedding_index)
            try:
                provenance = json.loads((directory / "source.json").read_text())
                model = provenance["model"]
                if not isinstance(model, str) or not model:
                    raise ValueError("model must be a nonempty string")
                if not all((directory / name).is_file() for name in ("index", "docid")):
                    raise ValueError("index and docid files are required")
            except (OSError, KeyError, TypeError, ValueError) as exc:
                parser.error(f"Cannot use prebuilt embeddings in {directory}: {exc}")
            args.embedding_model = model
        elif args.early_stopping == "semantic-novelty" and not args.generation_model.startswith("litellm/"):
            parser.error("On-demand semantic novelty requires LiteLLM generation or a prebuilt --embedding-index")
        if not 1 <= args.num_interaction <= 3:
            parser.error("AdaThinkQE requires --num_interaction between 1 and 3")
        if args.stopping_threshold is None:
            args.stopping_threshold = DEFAULT_THRESHOLDS[args.early_stopping]
        upper = 2 if args.early_stopping == "semantic-novelty" else 1
        if not 0 <= args.stopping_threshold <= upper:
            parser.error(f"--stopping-threshold must be between 0 and {upper}")
        if args.early_stopping in ("ranking-convergence", "semantic-novelty") and args.hits < TOP_K:
            parser.error(f"{args.early_stopping} requires --hits of at least {TOP_K}")
        if args.early_stopping == "lexical-information-gain":
            if (not args.bm25 or args.qld or args.impact or args.fields or args.language != "en"
                    or args.pretokenized or args.tokenizer or args.stopwords):
                parser.error("Lexical information gain requires BM25 with the default English contents analyzer")

    def __init__(self, args, search_api):
        self.method = args.early_stopping
        self.threshold = args.stopping_threshold
        self.round_limit = args.num_interaction
        self.history = {}
        if self.method == "lexical-information-gain":
            self.corpus = LexicalCorpus(search_api.searcher.index_dir)
        if self.method == "semantic-novelty":
            directory = getattr(args, "embedding_index", None)
            if directory:
                self.embeddings = EvidenceEmbeddings(index=FlatPassageIndex(directory))
            else:
                self.embeddings = EvidenceEmbeddings(LocalQwenEncoder(args.embedding_model))

    def evaluate(self, round_index, rankings, queries, expansions, document_text):
        """Record the evidence at this checkpoint and decide who needs another round."""
        if round_index == self.round_limit:
            return {qid: {"score": None, "stop_reason": "round_limit"} for qid in rankings}

        current = {qid: set(docids[:TOP_K]) for qid, docids in rankings.items()}
        if round_index == 0:
            self.history = ({qid: self.corpus.vocabulary(queries[qid]) for qid in rankings}
                            if self.method == "lexical-information-gain" else current)
            return {}

        if self.method == "semantic-novelty":
            scores = score_semantic_novelty(current, self.history, self.embeddings, document_text)

        decisions = {}
        for qid, docs in current.items():
            history = self.history[qid]
            if self.method == "ranking-convergence":
                score = jaccard(history, docs)
                stop = score >= self.threshold
                self.history[qid] = docs
            elif self.method == "semantic-novelty":
                score = scores[qid]
                stop = score is not None and score <= self.threshold
                history.update(docs)
            else:
                terms = self.corpus.vocabulary("\n".join(expansions[qid]))
                score = lexical_information_gain(terms, history, self.corpus.idf)
                stop = score <= self.threshold
                history.update(terms)
            decisions[qid] = {"score": score, "stop_reason": self.method if stop else None}
        return decisions


if __name__ == "__main__":
    import thinkqe

    thinkqe.run_cli(AdaptiveStopping)
