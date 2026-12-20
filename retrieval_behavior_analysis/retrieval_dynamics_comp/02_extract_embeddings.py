
import argparse
import json
import os
import tempfile
from pathlib import Path


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Extract missing SBERT embeddings and combine them with ground-truth embeddings."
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
        "--faiss-dir",
        type=Path,
        default=Path("/scratch-shared/scur0915/msmarco-sbert")
    )

    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir
    FAISS_DIR = args.faiss_dir
    THREADS = args.threads

    OUT = (
        args.experiment_dir
        if args.experiment_dir.is_absolute()
        else BASE / args.experiment_dir
    )

    CONFIG_PATH = OUT / "config.json"

    MISSING_PATH = OUT / "missing_docids.csv"
    RETRIEVED_PATH = OUT / "retrieved_docids.csv"

    ADDITIONAL_PATH = OUT / "additional_embeddings.npz"
    COMBINED_PATH = OUT / "combined_embeddings.npz"

    EXTRACTION_CONFIG_PATH = OUT / "embedding_extraction_config.json"

    INDEX_PATH = FAISS_DIR / "index"
    DOCIDS_PATH = FAISS_DIR / "docid"

    EXPECTED_DIM = 768
    EXPECTED_INDEX_SIZE = 8841823

    # Validate configuration
    if THREADS <= 0:
        parser.error("--threads must be positive")

    if not OUT.is_dir():
        raise FileNotFoundError(
            f"Experiment directory not found: {OUT}"
        )

    for path in [
        CONFIG_PATH,
        MISSING_PATH,
        RETRIEVED_PATH
    ]:

        if not path.is_file():
            raise FileNotFoundError(
                f"Required file not found: {path}"
            )

    for path in [
        ADDITIONAL_PATH,
        COMBINED_PATH,
        EXTRACTION_CONFIG_PATH
    ]:

        if path.exists() and not args.overwrite:
            raise FileExistsError(
                f"Existing file preserved: {path}\n"
                "Use --overwrite to regenerate embeddings."
            )

    # Load experiment configuration
    with CONFIG_PATH.open(encoding="utf-8") as f:
        config = json.load(f)

    DATASET = config["dataset"]
    MODEL = config["model"]
    CONDITION = config["condition"]
    SEEDS = config["seeds"]
    ROUNDS = config["rounds"]
    K = config["k"]

    GROUND_TRUTH_PATH = Path(
        config["ground_truth_embeddings_path"]
    )

    if not GROUND_TRUTH_PATH.is_file():
        raise FileNotFoundError(
            f"Ground-truth embeddings not found: {GROUND_TRUTH_PATH}"
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seeds:", SEEDS)
    print("Rounds:", ROUNDS)
    print("Top-k:", K)
    print("Ground truth:", GROUND_TRUTH_PATH)
    print("FAISS directory:", FAISS_DIR)
    print("Threads:", THREADS)
    print("Output:", OUT)

    # Load document IDs
    missing_df = pd.read_csv(
        MISSING_PATH,
        dtype={"doc_id": str}
    )

    retrieved_df = pd.read_csv(
        RETRIEVED_PATH,
        dtype={"doc_id": str}
    )

    for name, df in [
        ("Missing documents", missing_df),
        ("Retrieved documents", retrieved_df)
    ]:

        if "doc_id" not in df.columns:
            raise ValueError(
                f"{name}: missing doc_id column"
            )

        if df.doc_id.isna().any():
            raise ValueError(
                f"{name}: missing document IDs"
            )

        if df.doc_id.duplicated().any():
            raise ValueError(
                f"{name}: duplicate document IDs"
            )

    missing_ids = set(missing_df.doc_id)
    retrieved_ids = set(retrieved_df.doc_id)

    if not retrieved_ids:
        raise ValueError("Retrieved document IDs are empty")

    if not missing_ids.issubset(retrieved_ids):
        raise ValueError(
            "Missing document IDs are not a subset of retrieved IDs"
        )

    print("\nRetrieved documents:", len(retrieved_ids))
    print("Missing embeddings:", len(missing_ids))

    # Load existing ground-truth embeddings
    with np.load(
        GROUND_TRUTH_PATH,
        allow_pickle=False
    ) as data:

        if not {"docids", "embeddings"}.issubset(data.files):
            raise ValueError(
                "Invalid ground-truth embedding archive"
            )

        old_docids = data["docids"].astype(str)
        old_embeddings = data["embeddings"]

    # Validate existing embeddings
    if old_docids.ndim != 1:
        raise ValueError(
            "Ground-truth document IDs must be one-dimensional"
        )

    if len(old_docids) == 0:
        raise ValueError(
            "Ground-truth embedding archive is empty"
        )

    if len(set(old_docids)) != len(old_docids):
        raise ValueError(
            "Duplicate IDs in ground-truth embeddings"
        )

    expected_shape = (
        len(old_docids),
        EXPECTED_DIM
    )

    if old_embeddings.shape != expected_shape:
        raise ValueError(
            f"Expected ground-truth shape {expected_shape}, "
            f"found {old_embeddings.shape}"
        )

    if old_embeddings.dtype != np.float32:
        raise ValueError(
            f"Expected float32 embeddings, "
            f"found {old_embeddings.dtype}"
        )

    if not np.isfinite(old_embeddings).all():
        raise ValueError(
            "Invalid ground-truth embedding values"
        )

    old_norms = np.linalg.norm(
        old_embeddings,
        axis=1
    )

    if not np.isfinite(old_norms).all():
        raise ValueError(
            "Non-finite ground-truth embedding norms"
        )

    if np.any(old_norms == 0):
        raise ValueError(
            "Zero-norm ground-truth embeddings"
        )

    old_ids = set(old_docids)

    # Validate missing document IDs
    expected_missing = retrieved_ids - old_ids

    if missing_ids != expected_missing:
        raise ValueError(
            "Missing document IDs do not match the current "
            "ground-truth embedding archive.\n"
            "Rerun 01_collect_documents.py."
        )

    expected_retrieved_count = config["summary"][
        "unique_retrieved_documents"
    ]

    expected_missing_count = config["summary"][
        "missing_embeddings"
    ]

    if len(retrieved_ids) != expected_retrieved_count:
        raise ValueError(
            "Retrieved document count differs from config.json"
        )

    if len(missing_ids) != expected_missing_count:
        raise ValueError(
            "Missing document count differs from config.json"
        )

    print("\nGround-truth embeddings:", len(old_docids))
    print("Ground-truth shape:", old_embeddings.shape)

    # Initialise additional embeddings
    new_docids = np.empty(
        0,
        dtype=str
    )

    new_embeddings = np.empty(
        (0, EXPECTED_DIM),
        dtype=np.float32
    )

    # Extract missing embeddings
    if missing_ids:

        import faiss

        for path in [INDEX_PATH, DOCIDS_PATH]:

            if not path.is_file():
                raise FileNotFoundError(
                    f"FAISS file not found: {path}"
                )

        # Locate document positions
        positions = {}
        mapping_size = 0

        print("\nLocating documents in FAISS")

        with DOCIDS_PATH.open(encoding="utf-8") as f:

            for position, line in enumerate(f):

                doc_id = line.strip()
                mapping_size += 1

                if doc_id in missing_ids:

                    if doc_id in positions:
                        raise ValueError(
                            f"Duplicate document ID in FAISS: {doc_id}"
                        )

                    positions[doc_id] = position

        not_found = missing_ids - set(positions)

        print("Documents found:", len(positions))
        print("Documents not found:", len(not_found))

        if not_found:
            raise ValueError(
                f"{len(not_found)} documents missing from FAISS.\n"
                f"Examples: {sorted(not_found)[:10]}"
            )

        if mapping_size != EXPECTED_INDEX_SIZE:
            raise ValueError(
                f"Expected {EXPECTED_INDEX_SIZE} document IDs, "
                f"found {mapping_size}"
            )

        # Load full FAISS index
        print("\nLoading FAISS index")

        faiss.omp_set_num_threads(THREADS)

        index = faiss.read_index(
            str(INDEX_PATH)
        )

        print("Index type:", type(index).__name__)
        print("Index size:", index.ntotal)
        print("Embedding dimensions:", index.d)

        # Validate FAISS index
        if index.d != EXPECTED_DIM:
            raise ValueError(
                f"Expected dimension {EXPECTED_DIM}, "
                f"found {index.d}"
            )

        if index.ntotal != EXPECTED_INDEX_SIZE:
            raise ValueError(
                f"Expected {EXPECTED_INDEX_SIZE} vectors, "
                f"found {index.ntotal}"
            )

        if mapping_size != index.ntotal:
            raise ValueError(
                "FAISS document mapping and index size differ"
            )

        if not isinstance(index, faiss.IndexFlatIP):
            raise ValueError(
                f"Expected IndexFlatIP, "
                f"found {type(index).__name__}"
            )

        # Reconstruct missing vectors
        new_docids = np.array(
            sorted(positions),
            dtype=str
        )

        new_embeddings = np.empty(
            (len(new_docids), index.d),
            dtype=np.float32
        )

        print("\nExtracting missing embeddings")

        for i, doc_id in enumerate(new_docids):

            new_embeddings[i] = index.reconstruct(
                positions[doc_id]
            )

        del index

        # Validate extracted embeddings
        expected_shape = (
            len(missing_ids),
            EXPECTED_DIM
        )

        if new_embeddings.shape != expected_shape:
            raise ValueError(
                f"Expected extracted shape {expected_shape}, "
                f"found {new_embeddings.shape}"
            )

        if set(new_docids) != missing_ids:
            raise ValueError(
                "Extracted IDs do not match missing document IDs"
            )

        if not np.isfinite(new_embeddings).all():
            raise ValueError(
                "Invalid extracted embedding values"
            )

        norms = np.linalg.norm(
            new_embeddings,
            axis=1
        )

        if not np.isfinite(norms).all():
            raise ValueError(
                "Non-finite extracted embedding norms"
            )

        if np.any(norms == 0):
            raise ValueError(
                "Zero-norm extracted embeddings"
            )

        print("Extracted shape:", new_embeddings.shape)
        print("Minimum norm:", norms.min())
        print("Maximum norm:", norms.max())

    else:

        print("\nNo additional embeddings required")

    # Check for overlapping document IDs
    overlapping_ids = old_ids & set(new_docids)

    if overlapping_ids:
        raise ValueError(
            "Additional embeddings overlap with ground-truth embeddings"
        )

    # Combine existing and additional embeddings
    all_docids = np.concatenate([
        old_docids,
        new_docids
    ])

    all_embeddings = np.concatenate([
        old_embeddings,
        new_embeddings
    ], axis=0)

    # Validate combined embeddings
    expected_total = (
        len(old_docids) +
        len(new_docids)
    )

    expected_shape = (
        expected_total,
        EXPECTED_DIM
    )

    if len(all_docids) != expected_total:
        raise ValueError(
            "Unexpected combined document count"
        )

    if all_embeddings.shape != expected_shape:
        raise ValueError(
            f"Expected combined shape {expected_shape}, "
            f"found {all_embeddings.shape}"
        )

    combined_ids = set(all_docids)

    if len(combined_ids) != len(all_docids):
        raise ValueError(
            "Duplicate document IDs in combined embeddings"
        )

    if combined_ids != old_ids | missing_ids:
        raise ValueError(
            "Unexpected document IDs in combined embeddings"
        )

    if not np.isfinite(all_embeddings).all():
        raise ValueError(
            "Invalid combined embedding values"
        )

    # Verify retrieval coverage
    remaining = retrieved_ids - combined_ids

    coverage = (
        100 *
        len(retrieved_ids & combined_ids) /
        len(retrieved_ids)
    )

    if remaining:
        raise ValueError(
            f"{len(remaining)} retrieved documents still "
            "have missing embeddings"
        )

    # Save embedding archives
    def save_embeddings(path, docids, embeddings):

        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{path.stem}.",
            suffix=".npz",
            dir=path.parent
        )

        os.close(fd)

        try:

            np.savez(
                tmp_name,
                docids=docids,
                embeddings=embeddings
            )

            if args.overwrite:
                os.replace(tmp_name, path)
            else:
                os.link(tmp_name, path)

        finally:

            if os.path.exists(tmp_name):
                os.unlink(tmp_name)

    save_embeddings(
        ADDITIONAL_PATH,
        new_docids,
        new_embeddings
    )

    save_embeddings(
        COMBINED_PATH,
        all_docids,
        all_embeddings
    )

    # Save extraction configuration
    extraction_config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": config.get("ablation"),
        "seeds": SEEDS,
        "rounds": ROUNDS,
        "k": K,
        "experiment_dir": str(OUT),
        "collection_config_path": str(CONFIG_PATH),
        "ground_truth_embeddings_path": str(GROUND_TRUTH_PATH),
        "faiss_dir": str(FAISS_DIR),
        "faiss_index_path": str(INDEX_PATH),
        "faiss_docids_path": str(DOCIDS_PATH),
        "faiss_index_loaded": bool(missing_ids),
        "threads": THREADS,
        "embedding_dimension": EXPECTED_DIM,
        "embedding_dtype": str(all_embeddings.dtype),
        "additional_embeddings_path": str(ADDITIONAL_PATH),
        "combined_embeddings_path": str(COMBINED_PATH),
        "summary": {
            "ground_truth_embeddings": len(old_docids),
            "additional_embeddings": len(new_docids),
            "combined_embeddings": len(all_docids),
            "combined_shape": list(all_embeddings.shape),
            "retrieved_documents": len(retrieved_ids),
            "remaining_missing_embeddings": len(remaining),
            "embedding_coverage_percent": coverage
        }
    }

    with EXTRACTION_CONFIG_PATH.open(
        "w" if args.overwrite else "x",
        encoding="utf-8"
    ) as f:

        json.dump(
            extraction_config,
            f,
            indent=4
        )

    # Summary
    print("\nSummary")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Original embeddings:", len(old_docids))
    print("Additional embeddings:", len(new_docids))
    print("Combined embeddings:", len(all_docids))
    print("Combined shape:", all_embeddings.shape)
    print("Embedding dtype:", all_embeddings.dtype)
    print("Retrieved documents:", len(retrieved_ids))
    print("Remaining missing embeddings:", len(remaining))
    print(f"Embedding coverage: {coverage:.2f}%")

    print("\nSaved to:", OUT)
    print("Extraction completed")


if __name__ == "__main__":
    main()
