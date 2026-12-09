
import argparse
import csv
import importlib
import json

from collections import Counter
from datetime import datetime
from pathlib import Path


parser = argparse.ArgumentParser()

parser.add_argument(
    "--lucene-index",
    type=Path,
    required=True
)

parser.add_argument(
    "--runs-dir",
    type=Path,
    default=Path(
        "/scratch-shared/scur0920/thinkqe/outputs"
    )
)

parser.add_argument(
    "--output-dir",
    type=Path,
    default=Path(
        "/scratch-shared/scur0915/retrieval_analysis/"
        "filtering_reconstruction_validation"
    )
)

args = parser.parse_args()

module = importlib.import_module(
    "05_document_redundancy"
)

reconstruct_filtering = module.reconstruct_filtering

get_passage = module.create_passage_reader(
    args.lucene_index,
    "msmarco-v1-passage"
)

datasets = {
    "dl19": 43,
    "dl20": 54
}

K = 5

results = []
mismatches = []

for dataset, expected_queries in datasets.items():

    run_dir = (
        args.runs_dir
        / f"{dataset}_Qwen3.6__batched_s0"
    )

    trajectory_path = run_dir / "trajectory.jsonl"

    print(f"\nDataset: {dataset}")
    print(f"Trajectory: {trajectory_path}")

    query_ids = set()

    with trajectory_path.open(encoding="utf-8") as f:

        for line in f:

            record = json.loads(line)

            qid = str(record["query_id"])

            if qid in query_ids:
                raise ValueError(f"Duplicate query: {qid}")

            query_ids.add(qid)

            rounds = {
                item["round"]: item
                for item in record["rounds"]
            }

            if set(rounds) != {0, 1, 2, 3}:
                raise ValueError(
                    f"Unexpected rounds for query {qid}"
                )

            blacklist = set()

            for r in [1, 2, 3]:

                candidate_ids = rounds[r - 1]["top_docids"]

                candidates = [
                    get_passage(str(docid))
                    for docid in candidate_ids
                ]

                history = (
                    {
                        get_passage(str(docid))
                        for docid in rounds[r - 2]["top_docids"][:K]
                    }
                    if r >= 2
                    else set()
                )

                reconstructed = reconstruct_filtering(
                    candidates=candidates,
                    history=history,
                    blacklist=blacklist,
                    context_k=K,
                    filter_enabled=True
                )

                recorded = rounds[r]

                actual_ids = recorded["llm_input_docids"]

                actual_context = [
                    get_passage(str(docid))
                    for docid in actual_ids
                ]

                skipped = recorded["skipped_by_filter"]

                reasons = Counter(
                    item["reason"]
                    for item in skipped
                )

                actual_blacklist_rejections = reasons[
                    "blacklisted"
                ]

                actual_new_additions = reasons[
                    "top_k_two_rounds_ago (added to blacklist)"
                ]

                if (
                    actual_blacklist_rejections
                    + actual_new_additions
                    != len(skipped)
                ):
                    raise ValueError(
                        f"Unknown rejection reason: {reasons}"
                    )

                actual_inspected = (
                    len(actual_context) + len(skipped)
                )

                context_match = (
                    reconstructed["accepted"]
                    == actual_context
                )

                inspected_match = (
                    reconstructed["inspected"]
                    == actual_inspected
                )

                blacklist_match = (
                    reconstructed["blacklist_rejections"]
                    == actual_blacklist_rejections
                )

                additions_match = (
                    reconstructed["new_blacklist_additions"]
                    == actual_new_additions
                )

                all_match = all([
                    context_match,
                    inspected_match,
                    blacklist_match,
                    additions_match
                ])

                row = {
                    "dataset": dataset,
                    "query_id": qid,
                    "round": r,
                    "context_match": context_match,
                    "inspected_match": inspected_match,
                    "blacklist_match": blacklist_match,
                    "additions_match": additions_match,
                    "all_match": all_match,
                    "reconstructed_inspected":
                        reconstructed["inspected"],
                    "recorded_inspected":
                        actual_inspected,
                    "reconstructed_blacklist_rejections":
                        reconstructed["blacklist_rejections"],
                    "recorded_blacklist_rejections":
                        actual_blacklist_rejections,
                    "reconstructed_new_additions":
                        reconstructed["new_blacklist_additions"],
                    "recorded_new_additions":
                        actual_new_additions
                }

                results.append(row)

                if not all_match:

                    mismatches.append({
                        **row,
                        "query": record["query"],
                        "candidate_docids": candidate_ids,
                        "recorded_context_docids": actual_ids,
                        "recorded_context": actual_context,
                        "reconstructed_context":
                            reconstructed["accepted"],
                        "recorded_skipped": skipped
                    })

    if len(query_ids) != expected_queries:
        raise ValueError(
            f"{dataset}: expected {expected_queries} queries, "
            f"found {len(query_ids)}"
        )

    print(f"Queries validated: {len(query_ids)}")


timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

output_dir = args.output_dir / timestamp

output_dir.mkdir(parents=True, exist_ok=False)

with (output_dir / "validation_per_query.csv").open(
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(results[0].keys())
    )

    writer.writeheader()
    writer.writerows(results)


with (output_dir / "validation_mismatches.json").open(
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        mismatches,
        f,
        indent=2,
        ensure_ascii=False
    )


summary = []

checks = [
    "context_match",
    "inspected_match",
    "blacklist_match",
    "additions_match",
    "all_match"
]

for dataset in ["dl19", "dl20", "combined"]:

    for r in [1, 2, 3, "all"]:

        selected = [
            row for row in results
            if (
                dataset == "combined"
                or row["dataset"] == dataset
            )
            and (
                r == "all"
                or row["round"] == r
            )
        ]

        if not selected:
            continue

        row = {
            "dataset": dataset,
            "round": r,
            "observations": len(selected)
        }

        for check in checks:

            count = sum(
                item[check]
                for item in selected
            )

            row[f"{check}_count"] = count

            row[f"{check}_rate"] = (
                count / len(selected)
            )

        summary.append(row)


with (output_dir / "validation_summary.csv").open(
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(summary[0].keys())
    )

    writer.writeheader()
    writer.writerows(summary)


config = {
    "datasets": datasets,
    "model": "Qwen3.6",
    "seed": 0,
    "context_k": K,
    "filter_enabled": True,
    "generation_rounds": [1, 2, 3],
    "reconstruction_function":
        "05_document_redundancy.reconstruct_filtering",
    "comparison_unit": "exact_passage_text",
    "lucene_index": str(args.lucene_index),
    "runs_dir": str(args.runs_dir),
    "timestamp": timestamp
}

with (output_dir / "config.json").open(
    "w",
    encoding="utf-8"
) as f:

    json.dump(config, f, indent=2)


print("\nValidation results")

for dataset in ["dl19", "dl20", "combined"]:

    selected = [
        row for row in results
        if (
            dataset == "combined"
            or row["dataset"] == dataset
        )
    ]

    print(f"\n{dataset.upper()}")
    print(f"Contexts: {len(selected)}")

    for check in checks:

        count = sum(
            row[check]
            for row in selected
        )

        rate = 100 * count / len(selected)

        print(
            f"{check}: "
            f"{count}/{len(selected)} "
            f"({rate:.2f}%)"
        )

print(f"\nTotal mismatches: {len(mismatches)}")
print(f"Results saved to: {output_dir}")
