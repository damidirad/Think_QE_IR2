
import argparse
import json
from pathlib import Path


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Collect ThinkQE retrieval rankings and identify missing embeddings."
    )

    parser.add_argument(
        "--dataset",
        required=True,
        choices=["dl19", "dl20"]
    )

    parser.add_argument("--model", required=True)
    parser.add_argument("--seeds", nargs="+", type=int, default=[0])
    parser.add_argument("--k", type=int, default=5)

    parser.add_argument(
        "--rounds",
        nargs="+",
        type=int,
        default=[0, 1, 2, 3]
    )

    parser.add_argument("--ablation", type=str, default=None)

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("/scratch-shared/scur0915/retrieval_analysis")
    )

    parser.add_argument(
        "--ground-truth-dir",
        type=Path,
        default=None
    )

    parser.add_argument(
        "--runs-dir",
        type=Path,
        default=None
    )

    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir

    GROUND_TRUTH_DIR = (
        args.ground_truth_dir
        if args.ground_truth_dir is not None
        else BASE
    )

    DATASET = args.dataset
    MODEL = args.model
    K = args.k
    SEEDS = sorted(args.seeds)
    ROUNDS = sorted(args.rounds)
    ABLATION = args.ablation

    EXPECTED_QUERIES = {
        "dl19": 43,
        "dl20": 54
    }

    EXPECTED_JUDGMENTS = {
        "dl19": 9260,
        "dl20": 11386
    }

    # Validate arguments
    if K <= 0:
        parser.error("--k must be positive")

    if len(SEEDS) != len(set(SEEDS)) or min(SEEDS) < 0:
        parser.error(
            "--seeds must contain unique non-negative integers"
        )

    if len(ROUNDS) != len(set(ROUNDS)) or min(ROUNDS) < 0:
        parser.error(
            "--rounds must contain unique non-negative integers"
        )

    if ABLATION is not None:

        if not ABLATION or "/" in ABLATION or "\\" in ABLATION:
            parser.error("--ablation must be a valid directory tag")

        if ABLATION == "standard":
            parser.error("Omit --ablation for standard experiments")

    if not MODEL or "/" in MODEL or "\\" in MODEL:
        parser.error("--model must be a valid directory tag")

    # Select source directory
    if args.runs_dir is not None:

        SHARED = args.runs_dir

    elif MODEL == "Qwen3.6":

        SHARED = Path(
            "/scratch-shared/scur0920/thinkqe/outputs"
        )

    elif MODEL == "Qwen3.8-27B":

        SHARED = Path(
            "/scratch-shared/scur0900/thinkqe/outputs"
        )

    else:

        parser.error(
            "Unknown model location. Specify --runs-dir."
        )

    # Experiment tags
    SEED_TAG = "-".join(map(str, SEEDS))
    ROUND_TAG = "-".join(map(str, ROUNDS))

    ABLATION_TAG = f"{ABLATION}_" if ABLATION else ""
    CONDITION = ABLATION if ABLATION else "standard"

    # Input and output paths
    QRELS_PATH = GROUND_TRUTH_DIR / "ground_truth_qrels.csv"

    EMBEDDINGS_PATH = (
        GROUND_TRUTH_DIR / "ground_truth_embeddings.npz"
    )

    OUT = BASE / (
        f"{DATASET}_{MODEL}_{CONDITION}"
        f"_k{K}_s{SEED_TAG}_r{ROUND_TAG}"
    )

    # Validate paths
    if not SHARED.is_dir():
        raise FileNotFoundError(
            f"Source directory not found: {SHARED}"
        )

    for path in [QRELS_PATH, EMBEDDINGS_PATH]:

        if not path.is_file():
            raise FileNotFoundError(
                f"Required file not found: {path}"
            )

    if OUT.exists() and not OUT.is_dir():
        raise NotADirectoryError(OUT)

    if OUT.exists() and any(OUT.iterdir()) and not args.overwrite:

        raise FileExistsError(
            f"Output directory already contains files: {OUT}\n"
            "Use --overwrite to replace collection results."
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seeds:", SEEDS)
    print("Rounds:", ROUNDS)
    print("Top-k:", K)
    print("Source:", SHARED)
    print("Ground truth:", GROUND_TRUTH_DIR)
    print("Output:", OUT)

    # Load ground-truth judgments
    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={"query_id": str, "doc_id": str}
    )

    required_columns = {
        "query_id",
        "doc_id",
        "relevance",
        "dataset"
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels CSV columns")

    qrels = qrels[qrels.dataset == DATASET].copy()

    if qrels[["query_id", "doc_id"]].isna().any().any():
        raise ValueError("Missing query or document IDs")

    if qrels.duplicated(["query_id", "doc_id"]).any():
        raise ValueError("Duplicate ground-truth judgments")

    if not qrels.relevance.isin([0, 1, 2, 3]).all():
        raise ValueError("Invalid relevance grades")

    if len(qrels) != EXPECTED_JUDGMENTS[DATASET]:

        raise ValueError(
            f"Expected {EXPECTED_JUDGMENTS[DATASET]} judgments, "
            f"but found {len(qrels)}"
        )

    query_ids = set(qrels.query_id.unique())

    if len(query_ids) != EXPECTED_QUERIES[DATASET]:

        raise ValueError(
            f"Expected {EXPECTED_QUERIES[DATASET]} judged queries, "
            f"but found {len(query_ids)}"
        )

    print("\nGround truth")
    print("Judgments:", len(qrels))
    print("Judged queries:", len(query_ids))
    print("Unique judged documents:", qrels.doc_id.nunique())

    # Load available embedding IDs
    with np.load(EMBEDDINGS_PATH, allow_pickle=False) as data:

        if not {"docids", "embeddings"}.issubset(data.files):
            raise ValueError("Invalid embedding archive")

        embedding_ids = data["docids"].astype(str)

    if embedding_ids.ndim != 1:
        raise ValueError("Document IDs must be a one-dimensional array")

    available_ids = set(embedding_ids)

    if len(available_ids) != len(embedding_ids):
        raise ValueError("Duplicate IDs in ground-truth embeddings")

    missing_ground_truth = set(qrels.doc_id) - available_ids

    if missing_ground_truth:

        raise ValueError(
            f"{len(missing_ground_truth)} judged documents "
            "are missing from the ground-truth embedding archive"
        )

    print("Available embeddings:", len(available_ids))

    # Collect retrieval results
    frames = []
    source_files = []

    for seed in SEEDS:

        run = SHARED / (
            f"{DATASET}_{MODEL}__{ABLATION_TAG}batched_s{seed}"
        )

        if not run.is_dir():

            raise FileNotFoundError(
                f"Run directory not found: {run}"
            )

        for r in ROUNDS:

            path = run / f"bm25-aug{r}_result_retrieval.trec"

            if not path.is_file():

                raise FileNotFoundError(
                    f"Retrieval file not found: {path}"
                )

            source_files.append(str(path))

            df = pd.read_csv(
                path,
                sep=r"\s+",
                names=[
                    "query_id",
                    "Q0",
                    "doc_id",
                    "rank",
                    "score",
                    "tag"
                ],
                dtype={
                    "query_id": str,
                    "doc_id": str,
                    "rank": int
                }
            )

            # Select judged queries and top-k documents
            df = df[
                df.query_id.isin(query_ids) &
                df["rank"].between(1, K)
            ].copy()

            df = df.sort_values(["query_id", "rank"])

            # Validate retrieval lists
            counts = df.groupby("query_id").size()

            missing_queries = query_ids - set(counts.index)

            if missing_queries:

                raise ValueError(
                    f"Seed {seed}, round {r}: "
                    f"Missing queries: {sorted(missing_queries)}"
                )

            if not counts.eq(K).all():

                invalid_counts = counts[counts != K]

                raise ValueError(
                    f"Seed {seed}, round {r}: "
                    f"Invalid document counts:\n{invalid_counts}"
                )

            if df.duplicated(["query_id", "rank"]).any():

                raise ValueError(
                    f"Seed {seed}, round {r}: Duplicate ranks"
                )

            if df.duplicated(["query_id", "doc_id"]).any():

                raise ValueError(
                    f"Seed {seed}, round {r}: Duplicate documents"
                )

            if df["doc_id"].isna().any():

                raise ValueError(
                    f"Seed {seed}, round {r}: Missing document IDs"
                )

            if not np.isfinite(df["score"]).all():

                raise ValueError(
                    f"Seed {seed}, round {r}: Invalid retrieval scores"
                )

            # Record experimental identifiers
            df["seed"] = seed
            df["round"] = r

            frames.append(df)

            print(
                f"Seed {seed} | Round {r} | "
                f"Queries: {df.query_id.nunique()} | "
                f"Documents: {len(df)}"
            )

    # Combine retrieval results
    retrieval = pd.concat(
        frames,
        ignore_index=True
    )

    retrieval = retrieval.sort_values(
        ["seed", "round", "query_id", "rank"]
    ).reset_index(drop=True)

    expected_lists = (
        len(query_ids) *
        len(SEEDS) *
        len(ROUNDS)
    )

    expected_occurrences = expected_lists * K

    actual_lists = retrieval.groupby(
        ["query_id", "seed", "round"]
    ).ngroups

    if actual_lists != expected_lists:

        raise ValueError(
            f"Expected {expected_lists} retrieval lists, "
            f"but found {actual_lists}"
        )

    if len(retrieval) != expected_occurrences:

        raise ValueError(
            f"Expected {expected_occurrences} document occurrences, "
            f"but found {len(retrieval)}"
        )

    # Check embedding coverage
    retrieved_ids = set(retrieval.doc_id)

    existing = retrieved_ids & available_ids
    missing = retrieved_ids - available_ids

    coverage = (
        100 * len(existing) / len(retrieved_ids)
    )

    # Summary
    print("\nSummary")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Queries:", len(query_ids))
    print("Experimental runs:", len(SEEDS))
    print("Retrieval stages:", len(ROUNDS))
    print("Top-k:", K)
    print("Retrieval lists:", actual_lists)
    print("Total document occurrences:", len(retrieval))
    print("Unique retrieved documents:", len(retrieved_ids))
    print("Existing embeddings:", len(existing))
    print("Missing embeddings:", len(missing))
    print(f"Embedding coverage: {coverage:.2f}%")

    # Save results
    OUT.mkdir(parents=True, exist_ok=True)

    retrieval.to_csv(
        OUT / "retrieved_documents.csv",
        index=False
    )

    pd.DataFrame({
        "doc_id": sorted(missing)
    }).to_csv(
        OUT / "missing_docids.csv",
        index=False
    )

    pd.DataFrame({
        "doc_id": sorted(retrieved_ids)
    }).to_csv(
        OUT / "retrieved_docids.csv",
        index=False
    )

    # Save experiment configuration
    config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seeds": SEEDS,
        "rounds": ROUNDS,
        "k": K,
        "base_dir": str(BASE),
        "ground_truth_dir": str(GROUND_TRUTH_DIR),
        "qrels_path": str(QRELS_PATH),
        "ground_truth_embeddings_path": str(EMBEDDINGS_PATH),
        "runs_dir": str(SHARED),
        "output_dir": str(OUT),
        "source_files": source_files,
        "summary": {
            "judged_queries": len(query_ids),
            "experimental_runs": len(SEEDS),
            "retrieval_stages": len(ROUNDS),
            "retrieval_lists": actual_lists,
            "document_occurrences": len(retrieval),
            "unique_retrieved_documents": len(retrieved_ids),
            "existing_embeddings": len(existing),
            "missing_embeddings": len(missing),
            "embedding_coverage_percent": coverage
        }
    }

    with (OUT / "config.json").open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(config, f, indent=4)

    print("\nSaved to:", OUT)
    print("Collection completed")


if __name__ == "__main__":
    main()
