
import argparse
import csv
import os
import tempfile
from pathlib import Path

from pyserini.search import get_qrels


DEFAULT_OUTPUT = Path(
    "/scratch-shared/scur0915/retrieval_analysis/ground_truth_qrels.csv"
)

DATASETS = {
    "dl19": "dl19-passage",
    "dl20": "dl20-passage"
}

EXPECTED_COUNTS = {
    "dl19": 9260,
    "dl20": 11386
}

EXPECTED_QUERIES = {
    "dl19": 43,
    "dl20": 54
}


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Build ground-truth qrels from Pyserini."
    )

    parser.add_argument(
        "--datasets",
        nargs="+",
        choices=["dl19", "dl20"],
        default=["dl19", "dl20"]
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    args = parser.parse_args()

    # Configuration
    OUTPUT = args.output
    SELECTED_DATASETS = args.datasets

    if len(SELECTED_DATASETS) != len(set(SELECTED_DATASETS)):
        parser.error("--datasets must contain unique dataset names")

    if OUTPUT.exists() and not args.overwrite:
        raise FileExistsError(
            f"Existing file preserved: {OUTPUT}\n"
            "Use --overwrite to regenerate it."
        )

    print("Datasets:", SELECTED_DATASETS)
    print("Output:", OUTPUT)

    # Collect ground-truth judgments
    all_rows = []

    for dataset in SELECTED_DATASETS:

        qrels_name = DATASETS[dataset]
        qrels = get_qrels(qrels_name)

        rows = []
        seen = set()

        for qid, docs in qrels.items():

            for docid, relevance in docs.items():

                key = (str(qid), str(docid))

                if key in seen:
                    raise ValueError(
                        f"Duplicate qrel in {dataset}: {key}"
                    )

                seen.add(key)

                relevance = int(relevance)

                if relevance not in {0, 1, 2, 3}:
                    raise ValueError(
                        f"Invalid relevance grade in {dataset}: "
                        f"{qid}, {docid}, {relevance}"
                    )

                rows.append(
                    (str(qid), "0", str(docid), relevance, dataset)
                )

        # Validate judgment counts
        if len(rows) != EXPECTED_COUNTS[dataset]:
            raise ValueError(
                f"{dataset}: expected {EXPECTED_COUNTS[dataset]} "
                f"judgments, received {len(rows)}"
            )

        # Validate query counts
        if len(qrels) != EXPECTED_QUERIES[dataset]:
            raise ValueError(
                f"{dataset}: expected {EXPECTED_QUERIES[dataset]} "
                f"queries, received {len(qrels)}"
            )

        rows.sort(key=lambda r: (int(r[0]), int(r[2])))
        all_rows.extend(rows)

        print(
            f"{dataset}: {len(rows)} judgments, "
            f"{len(qrels)} queries"
        )

    # Validate combined results
    expected_total = sum(
        EXPECTED_COUNTS[dataset]
        for dataset in SELECTED_DATASETS
    )

    if len(all_rows) != expected_total:
        raise ValueError(
            f"Expected {expected_total} total judgments, "
            f"received {len(all_rows)}"
        )

    # Create output directory
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    # Write temporary file
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{OUTPUT.name}.",
        suffix=".tmp",
        dir=OUTPUT.parent
    )

    try:

        with os.fdopen(fd, "w", newline="", encoding="utf-8") as file:

            writer = csv.writer(file)

            writer.writerow([
                "query_id",
                "unused",
                "doc_id",
                "relevance",
                "dataset"
            ])

            writer.writerows(all_rows)

        if args.overwrite:
            os.replace(tmp_name, OUTPUT)
        else:
            os.link(tmp_name, OUTPUT)

    finally:

        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    # Summary
    print("\nSummary")
    print("Datasets:", SELECTED_DATASETS)
    print("Total judgments:", len(all_rows))
    print("Total queries:", sum(
        EXPECTED_QUERIES[dataset]
        for dataset in SELECTED_DATASETS
    ))

    print("\nSaved to:", OUTPUT)
    print("Analysis completed")


if __name__ == "__main__":
    main()
