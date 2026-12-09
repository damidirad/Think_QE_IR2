
import argparse
import os
import tempfile
from pathlib import Path


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Extract ground-truth SBERT embeddings from the FAISS index."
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

    import faiss
    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir
    FAISS_DIR = args.faiss_dir
    THREADS = args.threads

    QRELS_PATH = BASE / "ground_truth_qrels.csv"
    OUTPUT = BASE / "ground_truth_embeddings.npz"

    INDEX_PATH = FAISS_DIR / "index"
    DOCIDS_PATH = FAISS_DIR / "docid"

    EXPECTED_DIM = 768
    EXPECTED_INDEX_SIZE = 8841823

    EXPECTED_COUNTS = {
        "dl19": 9260,
        "dl20": 11386
    }

    EXPECTED_QUERIES = {
        "dl19": 43,
        "dl20": 54
    }

    # Validate configuration
    if THREADS <= 0:
        parser.error("--threads must be positive")

    if OUTPUT.exists() and not args.overwrite:
        raise FileExistsError(
            f"Existing file preserved: {OUTPUT}\n"
            "Use --overwrite to regenerate it."
        )

    for path in [QRELS_PATH, INDEX_PATH, DOCIDS_PATH]:
        if not path.is_file():
            raise FileNotFoundError(f"Required file not found: {path}")

    print("Configuration")
    print("Qrels:", QRELS_PATH)
    print("FAISS index:", INDEX_PATH)
    print("Document IDs:", DOCIDS_PATH)
    print("Threads:", THREADS)
    print("Output:", OUTPUT)

    # Load ground-truth judgments
    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={"query_id": str, "doc_id": str}
    )

    required_columns = {
        "query_id",
        "unused",
        "doc_id",
        "relevance",
        "dataset"
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels CSV columns")

    if qrels.empty:
        raise ValueError("Ground-truth qrels are empty")

    if qrels[["query_id", "doc_id", "dataset"]].isna().any().any():
        raise ValueError("Missing identifiers in ground-truth qrels")

    if qrels.duplicated(["dataset", "query_id", "doc_id"]).any():
        raise ValueError("Duplicate ground-truth judgments")

    if not qrels["relevance"].isin([0, 1, 2, 3]).all():
        raise ValueError("Invalid relevance grades")

    actual_counts = qrels.groupby("dataset").size().to_dict()

    if actual_counts != EXPECTED_COUNTS:
        raise ValueError(
            f"Unexpected judgment counts: {actual_counts}\n"
            f"Expected: {EXPECTED_COUNTS}"
        )

    actual_queries = (
        qrels.groupby("dataset")["query_id"]
        .nunique()
        .to_dict()
    )

    if actual_queries != EXPECTED_QUERIES:
        raise ValueError(
            f"Unexpected query counts: {actual_queries}\n"
            f"Expected: {EXPECTED_QUERIES}"
        )

    target_ids = set(qrels.doc_id)

    print("\nGround truth")
    print("Total judgments:", len(qrels))
    print("Unique ground-truth documents:", len(target_ids))

    # Find document positions in FAISS
    positions = {}
    mapping_size = 0

    print("\nScanning document IDs")

    with open(DOCIDS_PATH, encoding="utf-8") as f:

        for pos, line in enumerate(f):

            docid = line.strip()
            mapping_size += 1

            if docid in target_ids:

                if docid in positions:
                    raise ValueError(
                        f"Duplicate document ID in FAISS mapping: {docid}"
                    )

                positions[docid] = pos

    missing = target_ids - positions.keys()

    coverage = 100 * len(positions) / len(target_ids)

    print("Matched documents:", len(positions))
    print("Missing documents:", len(missing))
    print(f"Coverage: {coverage:.2f}%")

    if missing:
        raise ValueError(
            f"{len(missing)} ground-truth documents missing from FAISS.\n"
            f"Examples: {sorted(missing)[:10]}"
        )

    if mapping_size != EXPECTED_INDEX_SIZE:
        raise ValueError(
            f"Expected {EXPECTED_INDEX_SIZE} document IDs, "
            f"found {mapping_size}"
        )

    # Load FAISS index
    print("\nLoading FAISS index")

    faiss.omp_set_num_threads(THREADS)

    index = faiss.read_index(str(INDEX_PATH))

    print("Index type:", type(index).__name__)
    print("Index size:", index.ntotal)
    print("Embedding dimension:", index.d)

    # Validate FAISS index
    if index.d != EXPECTED_DIM:
        raise ValueError(
            f"Expected dimension {EXPECTED_DIM}, found {index.d}"
        )

    if index.ntotal != EXPECTED_INDEX_SIZE:
        raise ValueError(
            f"Expected {EXPECTED_INDEX_SIZE} indexed documents, "
            f"found {index.ntotal}"
        )

    if mapping_size != index.ntotal:
        raise ValueError(
            f"Document mapping contains {mapping_size} IDs, "
            f"but FAISS contains {index.ntotal} vectors"
        )

    if not isinstance(index, faiss.IndexFlatIP):
        raise ValueError(
            f"Expected IndexFlatIP, found {type(index).__name__}"
        )

    # Extract selected embeddings
    docids = sorted(positions)

    embeddings = np.empty(
        (len(docids), index.d),
        dtype=np.float32
    )

    print("\nExtracting embeddings")

    for i, docid in enumerate(docids):

        embeddings[i] = index.reconstruct(positions[docid])

    del index

    # Validate extracted embeddings
    expected_shape = (len(target_ids), EXPECTED_DIM)

    if embeddings.shape != expected_shape:
        raise ValueError(
            f"Expected shape {expected_shape}, "
            f"found {embeddings.shape}"
        )

    if not np.isfinite(embeddings).all():
        raise ValueError(
            "Embeddings contain NaN or infinite values"
        )

    norms = np.linalg.norm(embeddings, axis=1)

    if not np.isfinite(norms).all():
        raise ValueError(
            "Non-finite embedding norms detected"
        )

    if np.any(norms == 0):
        raise ValueError(
            "Zero-norm embeddings detected"
        )

    if set(docids) != target_ids:
        raise ValueError(
            "Extracted document IDs do not match ground truth"
        )

    # Save extracted embeddings
    BASE.mkdir(parents=True, exist_ok=True)

    fd, tmp_name = tempfile.mkstemp(
        prefix=".ground_truth_embeddings.",
        suffix=".npz",
        dir=BASE
    )

    os.close(fd)

    try:

        np.savez(
            tmp_name,
            docids=np.array(docids, dtype=str),
            embeddings=embeddings
        )

        if args.overwrite:
            os.replace(tmp_name, OUTPUT)
        else:
            os.link(tmp_name, OUTPUT)

    finally:

        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    # Summary
    print("\nSummary")
    print("Total judgments:", len(qrels))
    print("Unique ground-truth documents:", len(target_ids))
    print("Extracted embeddings:", len(embeddings))
    print("Embedding shape:", embeddings.shape)
    print("Embedding dtype:", embeddings.dtype)
    print(f"Coverage: {coverage:.2f}%")
    print("Minimum vector norm:", norms.min())
    print("Maximum vector norm:", norms.max())

    print("\nSaved to:", OUTPUT)
    print("Extraction completed")


if __name__ == "__main__":
    main()
