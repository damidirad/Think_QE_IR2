
import argparse
import json
from pathlib import Path


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Analyse semantic similarity, novelty and retrieval dynamics across ThinkQE rounds."
    )

    parser.add_argument(
        "--experiment-dir",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("/scratch-shared/scur0915/retrieval_analysis")
    )

    parser.add_argument(
        "--relevance-threshold",
        type=int,
        choices=[1, 2, 3],
        default=2
    )

    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir

    OUT = (
        args.experiment_dir
        if args.experiment_dir.is_absolute()
        else BASE / args.experiment_dir
    )

    CONFIG_PATH = OUT / "config.json"

    EXTRACTION_CONFIG_PATH = (
        OUT / "embedding_extraction_config.json"
    )

    RETRIEVAL_PATH = OUT / "retrieved_documents.csv"
    EMBEDDINGS_PATH = OUT / "combined_embeddings.npz"

    RELEVANCE_THRESHOLD = args.relevance_threshold
    EXPECTED_DIM = 768

    SAVE = OUT / f"semantic_similarity_rel{RELEVANCE_THRESHOLD}"

    EXPECTED_QUERIES = {
        "dl19": 43,
        "dl20": 54
    }

    EXPECTED_JUDGMENTS = {
        "dl19": 9260,
        "dl20": 11386
    }

    # Validate paths
    if not OUT.is_dir():
        raise FileNotFoundError(
            f"Experiment directory not found: {OUT}"
        )

    for path in [
        CONFIG_PATH,
        EXTRACTION_CONFIG_PATH,
        RETRIEVAL_PATH,
        EMBEDDINGS_PATH
    ]:

        if not path.is_file():
            raise FileNotFoundError(
                f"Required file not found: {path}"
            )

    if SAVE.exists() and any(SAVE.iterdir()) and not args.overwrite:

        raise FileExistsError(
            f"Output directory already contains files: {SAVE}\n"
            "Use --overwrite to regenerate semantic similarity results."
        )

    # Load experiment configuration
    with CONFIG_PATH.open(encoding="utf-8") as f:
        config = json.load(f)

    with EXTRACTION_CONFIG_PATH.open(encoding="utf-8") as f:
        extraction_config = json.load(f)

    DATASET = config["dataset"]
    MODEL = config["model"]
    CONDITION = config["condition"]
    ABLATION = config.get("ablation")
    SEEDS = sorted(config["seeds"])
    ROUNDS = sorted(config["rounds"])
    K = config["k"]

    QRELS_PATH = Path(config["qrels_path"])

    # Validate experiment configuration
    if DATASET not in EXPECTED_QUERIES:
        raise ValueError(f"Unsupported dataset: {DATASET}")

    if K <= 0:
        raise ValueError("Top-k must be positive")

    if not SEEDS or len(SEEDS) != len(set(SEEDS)) or min(SEEDS) < 0:
        raise ValueError("Invalid seed configuration")

    if not ROUNDS or ROUNDS != list(range(ROUNDS[-1] + 1)):
        raise ValueError(
            "Semantic novelty requires consecutive rounds starting at 0"
        )

    for key in [
        "dataset",
        "model",
        "condition",
        "ablation",
        "seeds",
        "rounds",
        "k"
    ]:

        if config.get(key) != extraction_config.get(key):

            raise ValueError(
                f"Collection and extraction configurations differ: {key}"
            )

    if extraction_config["embedding_dimension"] != EXPECTED_DIM:
        raise ValueError("Unexpected embedding dimension")

    if not QRELS_PATH.is_file():
        raise FileNotFoundError(
            f"Qrels not found: {QRELS_PATH}"
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seeds:", SEEDS)
    print("Rounds:", ROUNDS)
    print("Top-k:", K)
    print("Relevance threshold:", RELEVANCE_THRESHOLD)
    print("Qrels:", QRELS_PATH)
    print("Embeddings:", EMBEDDINGS_PATH)
    print("Output:", SAVE)

    # Load document embeddings
    with np.load(
        EMBEDDINGS_PATH,
        allow_pickle=False
    ) as data:

        if not {"docids", "embeddings"}.issubset(data.files):
            raise ValueError("Invalid embedding archive")

        ids = data["docids"].astype(str)
        E = data["embeddings"]

    # Validate embeddings
    if ids.ndim != 1:
        raise ValueError(
            "Document IDs must be one-dimensional"
        )

    if len(ids) == 0:
        raise ValueError("Embedding archive is empty")

    if len(set(ids)) != len(ids):
        raise ValueError(
            "Duplicate document IDs in embedding archive"
        )

    expected_shape = (
        len(ids),
        EXPECTED_DIM
    )

    if E.shape != expected_shape:

        raise ValueError(
            f"Expected embedding shape {expected_shape}, "
            f"found {E.shape}"
        )

    if E.dtype != np.float32:
        raise ValueError(
            f"Expected float32 embeddings, found {E.dtype}"
        )

    if not np.isfinite(E).all():
        raise ValueError(
            "Embeddings contain invalid values"
        )

    expected_combined_count = extraction_config["summary"][
        "combined_embeddings"
    ]

    if len(ids) != expected_combined_count:
        raise ValueError(
            "Embedding count differs from extraction configuration"
        )

    # Normalise embeddings for cosine similarity
    norms = np.linalg.norm(
        E,
        axis=1,
        keepdims=True
    )

    if not np.isfinite(norms).all():
        raise ValueError(
            "Non-finite embedding norms"
        )

    if np.any(norms == 0):
        raise ValueError(
            "Zero-norm embeddings detected"
        )

    E = E / norms

    idx = {
        doc_id: i
        for i, doc_id in enumerate(ids)
    }

    print("\nEmbeddings")
    print("Documents:", len(ids))
    print("Embedding shape:", E.shape)
    print("Embedding dtype:", E.dtype)

    # Load retrieval rankings
    retrieval = pd.read_csv(
        RETRIEVAL_PATH,
        dtype={
            "query_id": str,
            "doc_id": str,
            "seed": int,
            "round": int,
            "rank": int
        }
    )

    required_columns = {
        "query_id",
        "doc_id",
        "seed",
        "round",
        "rank"
    }

    if not required_columns.issubset(retrieval.columns):
        raise ValueError(
            "Invalid retrieval CSV columns"
        )

    if retrieval.empty:
        raise ValueError(
            "Retrieval rankings are empty"
        )

    if retrieval[["query_id", "doc_id"]].isna().any().any():
        raise ValueError(
            "Missing query or document IDs"
        )

    if set(retrieval.seed) != set(SEEDS):
        raise ValueError(
            "Retrieval seeds differ from config.json"
        )

    if set(retrieval["round"]) != set(ROUNDS):
        raise ValueError(
            "Retrieval rounds differ from config.json"
        )

    if retrieval.duplicated([
        "query_id", "seed", "round", "rank"
    ]).any():

        raise ValueError(
            "Duplicate retrieval ranks"
        )

    if retrieval.duplicated([
        "query_id", "seed", "round", "doc_id"
    ]).any():

        raise ValueError(
            "Duplicate documents within retrieval lists"
        )

    # Load ground-truth relevance judgments
    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={
            "query_id": str,
            "doc_id": str
        }
    )

    required_qrels_columns = {
        "query_id",
        "doc_id",
        "relevance",
        "dataset"
    }

    if not required_qrels_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels CSV columns")

    qrels = qrels[qrels.dataset == DATASET].copy()

    if qrels[["query_id", "doc_id"]].isna().any().any():
        raise ValueError(
            "Missing ground-truth identifiers"
        )

    if qrels.duplicated(["query_id", "doc_id"]).any():
        raise ValueError(
            "Duplicate ground-truth judgments"
        )

    if not qrels.relevance.isin([0, 1, 2, 3]).all():
        raise ValueError(
            "Invalid relevance grades"
        )

    if len(qrels) != EXPECTED_JUDGMENTS[DATASET]:
        raise ValueError(
            f"Unexpected judgment count: {len(qrels)}"
        )

    query_ids = set(qrels.query_id)

    if len(query_ids) != EXPECTED_QUERIES[DATASET]:
        raise ValueError(
            f"Expected {EXPECTED_QUERIES[DATASET]} judged queries, "
            f"found {len(query_ids)}"
        )

    if set(retrieval.query_id) != query_ids:
        raise ValueError(
            "Retrieved query IDs differ from judged query IDs"
        )

    # Construct gold-document sets
    gold = (
        qrels[qrels.relevance >= RELEVANCE_THRESHOLD]
        .groupby("query_id")
        .doc_id
        .apply(lambda x: sorted(set(x)))
        .to_dict()
    )

    # Include queries without gold documents
    gold = {
        qid: gold.get(qid, [])
        for qid in query_ids
    }

    gold_ids = {
        doc_id
        for documents in gold.values()
        for doc_id in documents
    }

    retrieved_ids = set(retrieval.doc_id)

    required_ids = retrieved_ids | gold_ids

    missing_ids = required_ids - set(idx)

    if missing_ids:

        raise ValueError(
            f"{len(missing_ids)} required embeddings are missing.\n"
            f"Examples: {sorted(missing_ids)[:10]}"
        )

    # Validate retrieval list completeness
    expected_lists = (
        len(query_ids) *
        len(SEEDS) *
        len(ROUNDS)
    )

    expected_occurrences = expected_lists * K

    if len(retrieval) != expected_occurrences:
        raise ValueError(
            f"Expected {expected_occurrences} retrieval occurrences, "
            f"found {len(retrieval)}"
        )

    list_counts = retrieval.groupby(
        ["query_id", "seed", "round"]
    ).size()

    if len(list_counts) != expected_lists:
        raise ValueError(
            f"Expected {expected_lists} retrieval lists, "
            f"found {len(list_counts)}"
        )

    if not list_counts.eq(K).all():
        raise ValueError(
            "Retrieval lists do not contain exactly k documents"
        )

    expected_combinations = {
        (qid, seed, r)
        for qid in query_ids
        for seed in SEEDS
        for r in ROUNDS
    }

    if set(list_counts.index) != expected_combinations:
        raise ValueError(
            "Missing query, seed or round combinations"
        )

    print("\nGround truth and retrieval")
    print("Judged queries:", len(query_ids))
    print("Queries with gold documents:", sum(bool(g) for g in gold.values()))
    print("Unique gold documents:", len(gold_ids))
    print("Unique retrieved documents:", len(retrieved_ids))
    print("Retrieval lists:", expected_lists)
    print("Document occurrences:", len(retrieval))
    print("Embedding coverage: 100%")

    # Pairwise cosine similarity
    def sim(a, b):

        a_indices = [idx[d] for d in a]
        b_indices = [idx[d] for d in b]

        similarities = (
            E[a_indices] @ E[b_indices].T
        )

        return np.clip(
            similarities,
            -1.0,
            1.0
        )

    # Mean similarity excluding identical document IDs
    def distinct_mean(a, b):

        if not a or not b:
            return np.nan

        s = sim(a, b)

        mask = (
            np.array(a)[:, None] !=
            np.array(b)[None, :]
        )

        return (
            float(s[mask].mean())
            if mask.any()
            else np.nan
        )

    # Analyse all queries, seeds and rounds
    rows = []

    precision_column = f"precision_at_{K}"
    recall_column = f"gold_recall_at_{K}"

    for (qid, seed), group in retrieval.groupby(
        ["query_id", "seed"],
        sort=True
    ):

        seen = set()
        prev = None

        g = gold[qid]
        gold_set = set(g)

        for r, df in group.groupby(
            "round",
            sort=True
        ):

            df = df.sort_values("rank")

            docs = df.doc_id.tolist()
            doc_set = set(docs)

            # Validate current retrieval list
            if len(docs) != K or len(doc_set) != K:

                raise ValueError(
                    f"Query {qid}, seed {seed}, round {r}: "
                    "invalid retrieval list"
                )

            if df["rank"].tolist() != list(range(1, K + 1)):

                raise ValueError(
                    f"Query {qid}, seed {seed}, round {r}: "
                    "invalid ranking positions"
                )

            # Within-round semantic similarity
            if K > 1:

                s = sim(docs, docs)

                within = float(
                    s[np.triu_indices(K, 1)].mean()
                )

            else:

                within = np.nan

            # Cross-round semantic similarity
            if prev is not None:

                cross = float(
                    sim(docs, prev).mean()
                )

                cross_distinct = distinct_mean(
                    docs,
                    prev
                )

                overlap = (
                    len(doc_set & set(prev)) / K
                )

            else:

                cross = np.nan
                cross_distinct = np.nan
                overlap = np.nan

            # Similarity to gold documents
            gold_similarity = distinct_mean(
                docs,
                g
            )

            # Identify previously unseen documents
            new = sorted(doc_set - seen)

            # Semantic novelty relative to retrieval history
            if new and seen:

                historical_similarity = sim(
                    new,
                    sorted(seen)
                )

                novelty = float(
                    (
                        1 -
                        historical_similarity.max(axis=1)
                    ).mean()
                )

            else:

                novelty = np.nan

            # Relevant-document retrieval
            hits = len(doc_set & gold_set)

            precision = hits / K

            recall = (
                hits / len(gold_set)
                if gold_set
                else np.nan
            )

            rows.append({
                "query_id": qid,
                "seed": seed,
                "round": r,
                "within_similarity": within,
                "cross_similarity": cross,
                "cross_distinct_ids": cross_distinct,
                "gold_similarity": gold_similarity,
                "overlap": overlap,
                "semantic_novelty": novelty,
                "new_documents": len(new),
                "gold_hits": hits,
                precision_column: precision,
                recall_column: recall
            })

            # Update retrieval history
            seen.update(docs)
            prev = docs

    # Construct per-seed results
    results = pd.DataFrame(rows)

    if len(results) != expected_lists:

        raise ValueError(
            f"Expected {expected_lists} metric observations, "
            f"found {len(results)}"
        )

    metric_columns = [
        column
        for column in results.columns
        if column not in ["query_id", "seed", "round"]
    ]

    # Aggregate across seeds for each query
    query_means = (
        results.groupby(
            ["query_id", "round"]
        )[metric_columns]
        .mean()
        .reset_index()
    )

    expected_query_rows = (
        len(query_ids) * len(ROUNDS)
    )

    if len(query_means) != expected_query_rows:

        raise ValueError(
            f"Expected {expected_query_rows} query-level observations, "
            f"found {len(query_means)}"
        )

    # Aggregate across queries
    summary = (
        query_means.groupby("round")[metric_columns]
        .mean()
    )

    std = (
        query_means.groupby("round")[metric_columns]
        .std()
    )

    # Count valid observations
    valid_per_seed = (
        results.groupby("round")[metric_columns]
        .count()
    )

    valid_per_query = (
        query_means.groupby("round")[metric_columns]
        .count()
    )

    # Calculate additional diagnostics
    diagnostics = (
        results.groupby("round")
        .agg(
            retrieval_lists=("query_id", "size"),
            valid_novelty_observations=(
                "semantic_novelty", "count"
            ),
            lists_with_new_documents=(
                "new_documents",
                lambda x: int(x.gt(0).sum())
            ),
            lists_without_new_documents=(
                "new_documents",
                lambda x: int(x.eq(0).sum())
            )
        )
    )

    diagnostics["no_new_documents_percent"] = (
        100 *
        diagnostics["lists_without_new_documents"] /
        diagnostics["retrieval_lists"]
    )

    diagnostics["valid_novelty_percent"] = (
        100 *
        diagnostics["valid_novelty_observations"] /
        diagnostics["retrieval_lists"]
    )

    # Save semantic similarity results
    SAVE.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        SAVE / "semantic_similarity_per_seed.csv",
        index=False
    )

    query_means.to_csv(
        SAVE / "semantic_similarity_per_query.csv",
        index=False
    )

    summary.to_csv(
        SAVE / "semantic_similarity_summary.csv"
    )

    std.to_csv(
        SAVE / "semantic_similarity_std.csv"
    )

    valid_per_seed.to_csv(
        SAVE / "valid_observations_per_seed.csv"
    )

    valid_per_query.to_csv(
        SAVE / "valid_observations_per_query.csv"
    )

    diagnostics.to_csv(
        SAVE / "semantic_similarity_diagnostics.csv"
    )

    # Save analysis configuration
    analysis_config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seeds": SEEDS,
        "rounds": ROUNDS,
        "k": K,
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "embedding_dimension": EXPECTED_DIM,
        "similarity_measure": "cosine",
        "embedding_normalisation": "L2",
        "experiment_dir": str(OUT),
        "collection_config_path": str(CONFIG_PATH),
        "extraction_config_path": str(EXTRACTION_CONFIG_PATH),
        "retrieval_path": str(RETRIEVAL_PATH),
        "qrels_path": str(QRELS_PATH),
        "embeddings_path": str(EMBEDDINGS_PATH),
        "output_dir": str(SAVE),
        "aggregation": {
            "first": "mean_across_seeds_per_query_and_round",
            "second": "mean_across_queries_per_round",
            "standard_deviation": "sample_std_across_query_means",
            "missing_values": "excluded_from_mean_and_std"
        },
        "metric_definitions": {
            "within_similarity": (
                "Mean cosine similarity across unique document "
                "pairs within the current retrieval list"
            ),
            "cross_similarity": (
                "Mean cosine similarity across all document pairs "
                "from current and previous retrieval lists"
            ),
            "cross_distinct_ids": (
                "Cross-round mean cosine similarity excluding "
                "pairs with identical document IDs"
            ),
            "gold_similarity": (
                "Mean cosine similarity between retrieved and "
                "gold documents excluding identical document IDs"
            ),
            "overlap": (
                "Fraction of current documents also retrieved "
                "in the immediately preceding round"
            ),
            "semantic_novelty": (
                "Mean of one minus maximum cosine similarity "
                "between each newly retrieved document and all "
                "documents retrieved in previous rounds"
            ),
            "new_documents": (
                "Number of documents not retrieved in any "
                "previous analysed round"
            ),
            "gold_hits": (
                "Number of retrieved documents meeting the "
                "relevance threshold"
            ),
            precision_column: (
                "Gold hits divided by retrieval depth"
            ),
            recall_column: (
                "Gold hits divided by total known gold documents"
            )
        },
        "summary": {
            "judged_queries": len(query_ids),
            "queries_with_gold_documents": sum(
                bool(g) for g in gold.values()
            ),
            "experimental_runs": len(SEEDS),
            "retrieval_stages": len(ROUNDS),
            "retrieval_lists": len(results),
            "document_occurrences": len(retrieval),
            "query_level_observations": len(query_means),
            "unique_retrieved_documents": len(retrieved_ids),
            "unique_gold_documents": len(gold_ids)
        }
    }

    with (SAVE / "config.json").open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            analysis_config,
            f,
            indent=4
        )

    # Summary
    print("\nSummary")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Queries:", results.query_id.nunique())
    print("Seeds:", results.seed.nunique())
    print("Rounds:", len(ROUNDS))
    print("Observations:", len(results))
    print("Query-level observations:", len(query_means))

    print("\nMean per round")
    print(summary.round(4).T)

    print("\nStandard deviation across queries")
    print(std.round(4).T)

    print("\nNo new documents (%)")
    print(
        diagnostics.loc[
            diagnostics.index > 0,
            "no_new_documents_percent"
        ].round(2)
    )

    print("\nValid novelty observations")
    print(
        diagnostics["valid_novelty_observations"]
    )

    print("\nSaved to:", SAVE)
    print("Analysis completed")


if __name__ == "__main__":
    main()
