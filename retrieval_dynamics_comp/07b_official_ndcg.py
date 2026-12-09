import argparse
import json
import subprocess

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


BASE = Path("/scratch-shared/scur0915/retrieval_analysis")

RUNS = Path.home() / "thinkqe_backup/raw_runs"

JAR = (
    Path.home()
    / ".cache/pyserini/eval"
    / "jtreceval-0.0.5-jar-with-dependencies.jar"
)

DATASETS = {
    "dl19": {"queries": 43, "judgments": 9260},
    "dl20": {"queries": 54, "judgments": 11386}
}

MODEL = "Qwen3.6"
SEED = 0
ROUNDS = [0, 1, 2, 3]


def evaluate(qrels_file, run_file, expected_qids):

    command = [
        "java",
        "-jar",
        str(JAR),
        "-c",
        "-q",
        "-m",
        "ndcg_cut.5,10",
        str(qrels_file),
        str(run_file)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    scores = {}
    aggregate = {}

    for line in result.stdout.splitlines():

        parts = line.split()

        if len(parts) != 3:
            continue

        metric, qid, value = parts

        if metric not in {"ndcg_cut_5", "ndcg_cut_10"}:
            continue

        value = float(value)

        if not np.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"Invalid score: {line}")

        if qid == "all":

            if metric in aggregate:
                raise ValueError(f"Duplicate aggregate: {metric}")

            aggregate[metric] = value

        else:

            key = (qid, metric)

            if key in scores:
                raise ValueError(f"Duplicate score: {key}")

            scores[key] = value

    expected_keys = {
        (qid, metric)
        for qid in expected_qids
        for metric in ["ndcg_cut_5", "ndcg_cut_10"]
    }

    if set(scores) != expected_keys:
        raise ValueError(
            f"Query coverage mismatch: {run_file}"
        )

    if set(aggregate) != {"ndcg_cut_5", "ndcg_cut_10"}:
        raise ValueError("Missing aggregate scores")

    for metric in aggregate:

        mean_score = np.mean([
            scores[(qid, metric)]
            for qid in expected_qids
        ])

        if abs(mean_score - aggregate[metric]) > 0.00010001:
            raise ValueError(
                f"Per-query mean mismatch: {metric}"
            )

    return scores, aggregate


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=BASE
    )

    parser.add_argument(
        "--runs-dir",
        type=Path,
        default=RUNS
    )

    args = parser.parse_args()

    if not JAR.is_file():
        raise FileNotFoundError(JAR)

    qrels_source = args.base_dir / "ground_truth_qrels.csv"

    qrels = pd.read_csv(
        qrels_source,
        dtype={"query_id": str, "doc_id": str}
    )

    required = {
        "dataset",
        "query_id",
        "doc_id",
        "relevance"
    }

    if not required.issubset(qrels.columns):
        raise ValueError("Missing qrels columns")

    if qrels.duplicated(
        ["dataset", "query_id", "doc_id"]
    ).any():
        raise ValueError("Duplicate judgments")

    if not qrels["relevance"].isin([0, 1, 2, 3]).all():
        raise ValueError("Invalid relevance grades")

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        args.base_dir
        / "official_ndcg"
        / timestamp
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    all_rows = []
    validation_rows = []
    comparison_rows = []
    source_files = []

    for dataset, expected in DATASETS.items():

        subset = qrels[
            qrels["dataset"] == dataset
        ].copy()

        qids = set(subset["query_id"])

        if len(subset) != expected["judgments"]:
            raise ValueError(
                f"{dataset}: incorrect judgment count"
            )

        if len(qids) != expected["queries"]:
            raise ValueError(
                f"{dataset}: incorrect query count"
            )

        qrels_file = output_dir / f"{dataset}_qrels.tsv"

        subset["unused"] = 0

        subset[
            ["query_id", "unused", "doc_id", "relevance"]
        ].to_csv(
            qrels_file,
            sep="\t",
            index=False,
            header=False
        )

        run_dir = (
            args.runs_dir
            / f"{dataset}_{MODEL}__batched_s{SEED}"
        )

        dataset_rows = []

        for round_id in ROUNDS:

            run_file = (
                run_dir
                / f"bm25-aug{round_id}_result_retrieval.trec"
            )

            metrics_file = Path(
                str(run_file) + ".metrics.json"
            )

            if not run_file.is_file():
                raise FileNotFoundError(run_file)

            if not metrics_file.is_file():
                raise FileNotFoundError(metrics_file)

            scores, aggregate = evaluate(
                qrels_file,
                run_file,
                qids
            )

            with metrics_file.open() as f:
                reference = json.load(f)

            reference_ndcg = float(
                reference["ndcg@10"]
            ) / 100

            official_ndcg = aggregate["ndcg_cut_10"]

            difference = official_ndcg - reference_ndcg

            passed = abs(difference) <= 0.00005001

            validation_rows.append({
                "dataset": dataset,
                "model": MODEL,
                "seed": SEED,
                "round": round_id,
                "reference_ndcg_at_10": reference_ndcg,
                "official_ndcg_at_10": official_ndcg,
                "difference": difference,
                "status": "passed" if passed else "failed"
            })

            print(
                f"{dataset} R{round_id}: "
                f"reference={reference_ndcg:.4f}, "
                f"official={official_ndcg:.4f}, "
                f"{'passed' if passed else 'FAILED'}"
            )

            if not passed:
                raise ValueError(
                    f"Reference mismatch: {dataset} R{round_id}"
                )

            source_files.extend([
                str(run_file),
                str(metrics_file)
            ])

            for qid in sorted(qids):

                dataset_rows.append({
                    "dataset": dataset,
                    "model": MODEL,
                    "seed": SEED,
                    "query_id": qid,
                    "round": round_id,
                    "ndcg_at_5": scores[
                        (qid, "ndcg_cut_5")
                    ],
                    "ndcg_at_10": scores[
                        (qid, "ndcg_cut_10")
                    ]
                })

        official = pd.DataFrame(dataset_rows)

        old_file = (
            args.base_dir
            / f"{dataset}_{MODEL}_standard_k5_s0_r0-1-2-3"
            / "case_studies_n5_rel2_exponential"
            / "all_query_metrics.csv"
        )

        old = pd.read_csv(
            old_file,
            dtype={"query_id": str}
        )

        if "seed" in old.columns:
            old = old[old["seed"] == SEED].copy()

        keys = ["query_id", "round"]

        metrics = ["ndcg_at_5", "ndcg_at_10"]

        if old.duplicated(keys).any():
            raise ValueError(
                f"Duplicate old observations: {dataset}"
            )

        comparison = official.merge(
            old[keys + metrics],
            on=keys,
            how="outer",
            suffixes=("_official", "_exponential"),
            validate="one_to_one",
            indicator=True
        )

        if not comparison["_merge"].eq("both").all():
            raise ValueError(
                f"Old and new query coverage mismatch: {dataset}"
            )

        comparison = comparison.drop(columns="_merge")

        for metric in metrics:

            comparison[f"{metric}_difference"] = (
                comparison[f"{metric}_official"]
                - comparison[f"{metric}_exponential"]
            )

        comparison_rows.append(comparison)

        all_rows.extend(dataset_rows)

        source_files.append(str(old_file))

    performance = pd.DataFrame(all_rows)

    expected_rows = sum(
        item["queries"] for item in DATASETS.values()
    ) * len(ROUNDS)

    if len(performance) != expected_rows:
        raise ValueError("Incorrect performance row count")

    if performance.duplicated(
        ["dataset", "model", "seed", "query_id", "round"]
    ).any():
        raise ValueError("Duplicate performance observations")

    validation = pd.DataFrame(validation_rows)

    if len(validation) != 8:
        raise ValueError("Incorrect validation count")

    if not validation["status"].eq("passed").all():
        raise ValueError("Performance validation failed")

    comparison = pd.concat(
        comparison_rows,
        ignore_index=True
    )

    summary = comparison.groupby(
        ["dataset", "round"]
    )[
        [
            "ndcg_at_10_official",
            "ndcg_at_10_exponential",
            "ndcg_at_10_difference"
        ]
    ].mean().reset_index()

    performance.to_csv(
        output_dir / "all_query_metrics.csv",
        index=False
    )

    validation.to_csv(
        output_dir / "performance_validation.csv",
        index=False
    )

    comparison.to_csv(
        output_dir / "ndcg_comparison_per_query.csv",
        index=False
    )

    summary.to_csv(
        output_dir / "ndcg_comparison_summary.csv",
        index=False
    )

    for dataset in DATASETS:

        performance[
            performance["dataset"] == dataset
        ].to_csv(
            output_dir / f"{dataset}_all_query_metrics.csv",
            index=False
        )

    config = {
        "datasets": DATASETS,
        "model": MODEL,
        "seed": SEED,
        "rounds": ROUNDS,
        "evaluator": "official_trec_eval",
        "wrapper": str(JAR),
        "ndcg_gain": "linear",
        "relevance_grades": [0, 1, 2, 3],
        "relevance_threshold_applied": False,
        "ndcg_per_query_precision": 4,
        "cutoffs": [5, 10],
        "qrels_source": str(qrels_source),
        "source_files": source_files,
        "timestamp": timestamp
    }

    with (output_dir / "config.json").open("w") as f:
        json.dump(config, f, indent=2)

    print("\nOfficial versus exponential nDCG@10")

    print(
        summary.round(6).to_string(index=False)
    )

    print("\nPerformance observations:", len(performance))

    print(
        "Validation passed:",
        validation["status"].eq("passed").sum(),
        "/ 8"
    )

    print("Results saved to:", output_dir)


if __name__ == "__main__":
    main()
