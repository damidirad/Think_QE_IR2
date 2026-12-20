import csv
import json
import struct
from pathlib import Path
from collections import Counter

import numpy as np

BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

EXP = BASE / "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

EMBED = Path(
    "/scratch-shared/scur0915/thinkqe/bright_embeddings/"
    "reason-embed-qwen3-4b-0928"
)

MODEL = "hanhainebula/reason-embed-qwen3-4b-0928"
REVISION = "3d6370ba43a5f5b805eb8f544e1cf43ce472d702"

DOMAINS = [
    "biology",
    "earth_science",
    "economics",
    "psychology",
    "robotics",
    "stackoverflow",
    "sustainable_living",
]

OUTPUT = EXP / "combined_embeddings.npz"
CONFIG = EXP / "embedding_extraction_config.json"
SUMMARY = EXP / "embedding_extraction_summary.csv"

for path in [OUTPUT, CONFIG, SUMMARY]:
    if path.exists():
        raise FileExistsError(path)


class FlatPassageIndex:

    HEADER = struct.Struct("<4siq16x?iQ")

    def __init__(self, directory):

        directory = Path(directory)
        path = directory / "index"

        with path.open("rb") as stream:
            header = stream.read(self.HEADER.size)

        if len(header) != self.HEADER.size:
            raise ValueError(f"Incomplete FAISS header: {path}")

        magic, dimension, rows, trained, metric, elements = (
            self.HEADER.unpack(header)
        )

        if (
            magic != b"IxFI"
            or not trained
            or metric != 0
            or dimension <= 0
            or rows <= 0
            or elements != rows * dimension
            or path.stat().st_size
            != self.HEADER.size + 4 * elements
        ):
            raise ValueError(f"Invalid IndexFlatIP: {path}")

        self.dimension = dimension
        self.n_rows = rows
        self.rows = {}
        self.duplicate_ids = 0

        count = 0

        with (directory / "docid").open(
            encoding="utf-8"
        ) as stream:

            for count, line in enumerate(stream, start=1):

                docid = line.rstrip("\r\n").replace(" ", "_")

                if not docid:
                    raise ValueError(
                        f"Empty document ID: {directory}"
                    )

                if docid in self.rows:
                    self.duplicate_ids += 1

                self.rows.setdefault(docid, count - 1)

        if count != rows:
            raise ValueError(
                f"Vector and document counts differ: {directory}"
            )

        self.matrix = np.memmap(
            path,
            dtype="<f4",
            mode="r",
            offset=self.HEADER.size,
            shape=(rows, dimension),
        )

    def read(self, docids):

        missing = [
            docid for docid in docids
            if docid not in self.rows
        ]

        if missing:
            raise ValueError(
                f"{len(missing)} missing document IDs: "
                f"{missing[:10]}"
            )

        indices = [self.rows[docid] for docid in docids]

        return np.asarray(
            self.matrix[indices],
            dtype=np.float32,
        )


with (EXP / "required_embedding_docids.csv").open() as f:
    required = list(csv.DictReader(f))

keys = [
    (row["domain"], row["doc_id"])
    for row in required
]

if len(keys) != 11960:
    raise ValueError("Unexpected required document count")

if len(set(keys)) != len(keys):
    raise ValueError("Duplicate required document IDs")

if set(domain for domain, _ in keys) != set(DOMAINS):
    raise ValueError("Unexpected domain coverage")

all_domains = []
all_docids = []
all_embeddings = []
summary = []
sources = {}
dimensions = set()

for domain in DOMAINS:

    directory = EMBED / domain

    metadata = json.loads(
        (directory / "source.json").read_text()
    )

    if metadata["model"] != MODEL:
        raise ValueError(f"{domain}: unexpected embedding model")

    if metadata["revision"] != REVISION:
        raise ValueError(f"{domain}: unexpected revision")

    sources[domain] = metadata

    index = FlatPassageIndex(directory)

    docids = sorted(
        docid for d, docid in keys
        if d == domain
    )

    vectors = index.read(docids)

    if vectors.shape != (len(docids), index.dimension):
        raise ValueError(f"{domain}: invalid embedding shape")

    if not np.isfinite(vectors).all():
        raise ValueError(f"{domain}: nonfinite vectors")

    norms = np.linalg.norm(vectors, axis=1)

    if not np.isfinite(norms).all() or (norms <= 0).any():
        raise ValueError(f"{domain}: invalid vector norms")

    normalized = vectors / norms[:, None]

    normalized_norms = np.linalg.norm(
        normalized, axis=1
    )

    if not np.allclose(
        normalized_norms, 1.0, atol=1e-5
    ):
        raise ValueError(f"{domain}: normalization failed")

    dimensions.add(index.dimension)

    all_domains.extend([domain] * len(docids))
    all_docids.extend(docids)
    all_embeddings.append(normalized)

    summary.append({
        "domain": domain,
        "index_vectors": index.n_rows,
        "dimension": index.dimension,
        "duplicate_normalized_index_ids": index.duplicate_ids,
        "required_documents": len(docids),
        "matched_documents": len(vectors),
        "missing_documents": 0,
        "original_norm_min": float(norms.min()),
        "original_norm_mean": float(norms.mean()),
        "original_norm_max": float(norms.max()),
        "normalized_norm_min": float(normalized_norms.min()),
        "normalized_norm_max": float(normalized_norms.max()),
    })

    print(
        f"{domain}: "
        f"index={index.n_rows}, "
        f"dimension={index.dimension}, "
        f"matched={len(docids)}/{len(docids)}, "
        f"duplicate_index_ids={index.duplicate_ids}, "
        f"original_norm_mean={norms.mean():.6f}",
        flush=True,
    )

    del index, vectors, normalized

if len(dimensions) != 1:
    raise ValueError("Inconsistent embedding dimensions")

matrix = np.concatenate(all_embeddings, axis=0)

dimension = dimensions.pop()

if matrix.shape != (11960, dimension):
    raise ValueError("Unexpected combined embedding shape")

output_keys = list(zip(all_domains, all_docids))

if len(set(output_keys)) != len(output_keys):
    raise ValueError("Duplicate extracted document keys")

if set(output_keys) != set(keys):
    raise ValueError("Extracted document coverage mismatch")

norms = np.linalg.norm(matrix, axis=1)

if not np.allclose(norms, 1.0, atol=1e-5):
    raise ValueError("Combined vector normalization failed")

with OUTPUT.open("xb") as f:
    np.savez_compressed(
        f,
        domains=np.asarray(all_domains),
        docids=np.asarray(all_docids),
        embeddings=matrix.astype(np.float32, copy=False),
    )

with SUMMARY.open("x", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

config = {
    "dataset": "bright",
    "retrieval_model": "Qwen3.6",
    "seed": 0,
    "embedding_model": MODEL,
    "revision": REVISION,
    "index_directory": str(EMBED),
    "extraction_method": "memory_mapped_faiss_indexflatip",
    "implementation_reference": (
        "origin/extensions/adaptive_rounds:adathinkqe.py"
        "::FlatPassageIndex"
    ),
    "document_identity": ["domain", "doc_id"],
    "document_id_normalization": "replace_spaces_with_underscores",
    "duplicate_index_id_policy": "keep_first",
    "normalization": "L2",
    "dtype": str(matrix.dtype),
    "dimension": dimension,
    "required_documents": len(keys),
    "matched_documents": len(matrix),
    "missing_documents": 0,
    "domain_counts": dict(Counter(all_domains)),
    "sources": sources,
}

with CONFIG.open("x") as f:
    json.dump(config, f, indent=2)

print(f"\nRequired documents: {len(keys)}")
print(f"Matched documents: {len(matrix)}")
print("Missing documents: 0")
print(f"Embedding shape: {matrix.shape}")
print(f"Embedding dtype: {matrix.dtype}")
print(f"Norm range: {norms.min():.6f}-{norms.max():.6f}")
print(f"Saved: {OUTPUT}")
