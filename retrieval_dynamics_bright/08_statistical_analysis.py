import argparse
import json

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


BASE = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright"
)

EXPERIMENT = (
    "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
)

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}

SEMANTIC_METRICS = [
    "within_similarity",
    "cross_similarity",
    "cross_distinct_ids",
    "gold_similarity",
    "overlap",
    "semantic_novelty",
    "semantic_novelty_zero_filled",
    "new_documents",
    "gold_hits",
]

REACHABILITY_METRICS = [
    "current_gold",
    "new_gold",
    "retained_gold",
    "lost_gold",
    "recovered_gold",
    "cumulative_gold",
    "recall",
    "cumulative_recall",
]

REDUNDANCY_METRICS = [
    "inspected_candidates",
    "blacklist_rejections",
    "new_blacklist_additions",
    "total_rejected",
    "rejection_rate",
    "blacklist_size_text",
    "raw_topk_overlap",
    "repeated_previous_context",
    "repeated_historical_context",
    "new_context_passages",
    "context_repetition_rate",
    "context_repetition_rate_docids",
    "unique_context_passages",
    "within_context_duplicates",
    "within_context_duplicate_rate",
    "context_has_duplicate_texts",
]

EXPANSION_METRICS = [
    "expansion_words",
    "unique_expansion_terms",
    "new_expansion_terms",
    "repeated_expansion_terms",
    "lexical_novelty",
    "original_query_jaccard",
    "previous_expansion_jaccard",
    "bm25_query_words",
    "bm25_unique_terms",
    "bm25_new_terms",
    "bm25_removed_terms",
    "bm25_previous_round_jaccard",
]

PERFORMANCE_METRICS = [
    "ndcg_at_5",
    "ndcg_at_10",
]

KEYS = ["domain", "query_id"]


def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(path)

    return pd.read_csv(
        path,
        dtype={"query_id": str, "doc_id": str}
    )


def validate_data(df, metrics, rounds, expected_keys):

    required = {
        "domain",
        "query_id",
        "seed",
        "round",
        *metrics,
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.duplicated(KEYS + ["seed", "round"]).any():
        raise ValueError("Duplicate observations")

    if set(df["seed"]) != {0}:
        raise ValueError("Unexpected seeds")

    if set(df["round"]) != set(rounds):
        raise ValueError("Unexpected rounds")

    if "dataset" in df.columns:
        if set(df["dataset"]) != {"bright"}:
            raise ValueError("Unexpected dataset")

    if "model" in df.columns:
        if set(df["model"]) != {"Qwen3.6"}:
            raise ValueError("Unexpected model")

    actual_keys = set(
        df[KEYS].itertuples(index=False, name=None)
    )

    if actual_keys != expected_keys:
        raise ValueError("Query identities do not match")

    counts = df.groupby(KEYS).size()

    if not counts.eq(len(rounds)).all():
        raise ValueError("Incomplete query-round coverage")

    if len(df) != len(expected_keys) * len(rounds):
        raise ValueError("Unexpected observation count")

    for metric in metrics:
        df[metric] = pd.to_numeric(
            df[metric],
            errors="raise"
        )

        if np.isinf(df[metric].to_numpy()).any():
            raise ValueError(f"Infinite values: {metric}")


def domain_arrays(frame, metric):

    groups = []

    for domain in DOMAINS:

        values = (
            frame.loc[frame["domain"] == domain, metric]
            .dropna()
            .to_numpy(dtype=float)
        )

        if len(values):
            groups.append(values)

    return groups


def point_estimate(groups, aggregation):

    if not groups:
        return np.nan

    if aggregation == "macro":
        return float(np.mean([x.mean() for x in groups]))

    return float(np.concatenate(groups).mean())


def group_weights(groups, aggregation):

    if aggregation == "macro":
        return np.full(len(groups), 1 / len(groups))

    sizes = np.asarray([len(x) for x in groups])

    return sizes / sizes.sum()


def bootstrap_ci(groups, aggregation, rng, n_resamples):

    if not groups or sum(map(len, groups)) < 2:
        return np.nan, np.nan

    weights = group_weights(groups, aggregation)

    estimates = np.zeros(n_resamples)

    for values, weight in zip(groups, weights):

        n = len(values)

        indices = rng.integers(
            0,
            n,
            size=(n_resamples, n)
        )

        estimates += weight * values[indices].mean(axis=1)

    lower, upper = np.quantile(
        estimates,
        [0.025, 0.975]
    )

    return float(lower), float(upper)


def paired_permutation_test(
    groups,
    aggregation,
    rng,
    n_resamples
):

    if not groups or sum(map(len, groups)) < 2:
        return np.nan

    observed = abs(
        point_estimate(groups, aggregation)
    )

    weights = group_weights(groups, aggregation)

    permuted = np.zeros(n_resamples)

    for differences, weight in zip(groups, weights):

        signs = rng.choice(
            [-1, 1],
            size=(n_resamples, len(differences))
        )

        permuted += (
            weight
            * (signs * differences).mean(axis=1)
        )

    extreme = np.sum(
        np.abs(permuted) >= observed - 1e-12
    )

    return float(
        (extreme + 1) / (n_resamples + 1)
    )


def cohens_dz(differences):

    if len(differences) < 2:
        return np.nan

    sd = np.std(differences, ddof=1)

    if sd == 0:
        return np.nan

    return float(np.mean(differences) / sd)


def holm_correction(p_values):

    p_values = np.asarray(p_values, dtype=float)

    adjusted = np.full(len(p_values), np.nan)

    valid = np.flatnonzero(
        np.isfinite(p_values)
    )

    ordered = valid[
        np.argsort(p_values[valid])
    ]

    m = len(ordered)
    running_max = 0.0

    for rank, index in enumerate(ordered):

        value = (m - rank) * p_values[index]

        running_max = max(running_max, value)

        adjusted[index] = min(running_max, 1.0)

    return adjusted


def analyse_metrics(
    df,
    metrics,
    metadata,
    rng,
    n_resamples,
    ci_rows,
    test_rows
):

    rounds = sorted(df["round"].unique())

    n_total = len(df[KEYS].drop_duplicates())

    for metric in metrics:

        for r in rounds:

            selected = df.loc[df["round"] == r]

            groups = domain_arrays(selected, metric)

            values = (
                np.concatenate(groups)
                if groups else np.array([])
            )

            for aggregation in ["macro", "pooled"]:

                lower, upper = bootstrap_ci(
                    groups,
                    aggregation,
                    rng,
                    n_resamples
                )

                ci_rows.append({
                    **metadata,
                    "aggregation": aggregation,
                    "metric": metric,
                    "round": int(r),
                    "n_total_queries": n_total,
                    "n_valid_queries": len(values),
                    "n_missing_queries": n_total - len(values),
                    "n_valid_domains": len(groups),
                    "mean": point_estimate(
                        groups, aggregation
                    ),
                    "std": (
                        float(values.std(ddof=1))
                        if len(values) > 1 else np.nan
                    ),
                    "ci_lower": lower,
                    "ci_upper": upper,
                    "confidence_level": 0.95,
                })

        pivot = df.pivot(
            index=KEYS,
            columns="round",
            values=metric
        )

        comparisons = list(
            zip(rounds[:-1], rounds[1:])
        )

        if 0 in rounds and 3 in rounds:
            comparisons.append((0, 3))

        for r_a, r_b in comparisons:

            paired = pivot[[r_a, r_b]].dropna()

            paired = paired.reset_index()

            paired["difference"] = (
                paired[r_b] - paired[r_a]
            )

            groups = domain_arrays(
                paired, "difference"
            )

            groups_a = domain_arrays(paired, r_a)
            groups_b = domain_arrays(paired, r_b)

            differences = paired[
                "difference"
            ].to_numpy(dtype=float)

            for aggregation in ["macro", "pooled"]:

                lower, upper = bootstrap_ci(
                    groups,
                    aggregation,
                    rng,
                    n_resamples
                )

                p_value = paired_permutation_test(
                    groups,
                    aggregation,
                    rng,
                    n_resamples
                )

                test_rows.append({
                    **metadata,
                    "aggregation": aggregation,
                    "metric": metric,
                    "round_a": int(r_a),
                    "round_b": int(r_b),
                    "n_total_queries": n_total,
                    "n_paired_queries": len(differences),
                    "n_paired_domains": len(groups),
                    "mean_a_paired": point_estimate(
                        groups_a, aggregation
                    ),
                    "mean_b_paired": point_estimate(
                        groups_b, aggregation
                    ),
                    "mean_difference": point_estimate(
                        groups, aggregation
                    ),
                    "difference_ci_lower": lower,
                    "difference_ci_upper": upper,
                    "cohens_dz": cohens_dz(differences),
                    "n_increased": int(
                        np.sum(differences > 0)
                    ),
                    "n_decreased": int(
                        np.sum(differences < 0)
                    ),
                    "n_unchanged": int(
                        np.sum(differences == 0)
                    ),
                    "p_value": p_value,
                })


def calculate_performance(root, qrels, runs_dir):

    import subprocess

    jar = (
        Path.home()
        / ".cache/pyserini/eval"
        / "jtreceval-0.0.5-jar-with-dependencies.jar"
    )

    qrels_dir = (
        Path.home()
        / "project/Think_QE_IR2/bright/data/pyserini_qrels"
    )

    if not jar.is_file():
        raise FileNotFoundError(jar)

    rows = []

    for domain, expected_count in DOMAINS.items():

        qrels_file = qrels_dir / f"{domain}.tsv"

        if not qrels_file.is_file():
            raise FileNotFoundError(qrels_file)

        expected_qids = set(
            qrels.loc[
                qrels["domain"] == domain,
                "query_id"
            ]
        )

        if len(expected_qids) != expected_count:
            raise ValueError(
                f"Unexpected query count: {domain}"
            )

        original_qrels = pd.read_csv(
            qrels_file,
            sep=r"\s+",
            header=None,
            names=[
                "query_id",
                "unused",
                "doc_id",
                "relevance"
            ],
            dtype={
                "query_id": str,
                "doc_id": str
            }
        )

        original_judgments = set(
            original_qrels[
                ["query_id", "doc_id", "relevance"]
            ].itertuples(index=False, name=None)
        )

        validated_judgments = set(
            qrels.loc[
                qrels["domain"] == domain,
                ["query_id", "doc_id", "relevance"]
            ].itertuples(index=False, name=None)
        )

        if original_judgments != validated_judgments:
            raise ValueError(
                f"Qrels mismatch: {domain}"
            )

        if len(original_qrels) != len(original_judgments):
            raise ValueError(
                f"Duplicate qrels: {domain}"
            )

        for r in range(4):

            run_file = (
                runs_dir
                / f"{domain}_Qwen3.6__batched_s0"
                / f"bm25-aug{r}_result_retrieval.trec"
            )

            if not run_file.is_file():
                raise FileNotFoundError(run_file)

            command = [
                "java",
                "-jar",
                str(jar),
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

            scores = {
                "ndcg_cut_5": {},
                "ndcg_cut_10": {}
            }

            aggregate_scores = {}

            for line in result.stdout.splitlines():

                fields = line.split()

                if len(fields) != 3:
                    continue

                metric, qid, value = fields

                if metric not in scores:
                    continue

                value = float(value)

                if not np.isfinite(value) or not 0 <= value <= 1:
                    raise ValueError(
                        f"Invalid nDCG: {domain}, {r}, {qid}"
                    )

                if qid == "all":
                    aggregate_scores[metric] = value
                    continue

                if qid in scores[metric]:
                    raise ValueError(
                        f"Duplicate score: {domain}, {r}, {qid}"
                    )

                scores[metric][qid] = value

            for metric, values in scores.items():

                if set(values) != expected_qids:
                    raise ValueError(
                        f"Query mismatch: {domain}, {r}, {metric}"
                    )

                if metric not in aggregate_scores:
                    raise ValueError(
                        f"Missing aggregate: {domain}, {r}, {metric}"
                    )

                calculated_mean = np.mean(
                    list(values.values())
                )

                if abs(
                    calculated_mean - aggregate_scores[metric]
                ) > 0.0001 + 1e-12:
                    raise ValueError(
                        f"Aggregate mismatch: {domain}, {r}, {metric}"
                    )

            for qid in sorted(expected_qids):

                rows.append({
                    "dataset": "bright",
                    "domain": domain,
                    "model": "Qwen3.6",
                    "seed": 0,
                    "query_id": qid,
                    "round": r,
                    "ndcg_at_5": scores["ndcg_cut_5"][qid],
                    "ndcg_at_10": scores["ndcg_cut_10"][qid]
                })

        print(
            f"Official nDCG extracted: {domain}",
            flush=True
        )

    performance = pd.DataFrame(rows)

    if len(performance) != 2996:
        raise ValueError(
            "Expected 2996 performance observations"
        )

    return performance


def validate_performance(performance, runs_dir):

    rows = []

    for domain in DOMAINS:

        path = (
            runs_dir
            / f"{domain}_Qwen3.6__batched_s0"
            / "metrics_per_round.txt"
        )

        import re

        matches = re.findall(
            r"round\s+(\d+):\s*ndcg@10\s*=\s*([0-9.]+)",
            path.read_text(),
            flags=re.IGNORECASE
        )

        reference = {
            int(r): float(value)
            for r, value in matches
        }

        if set(reference) != {0, 1, 2, 3}:
            raise ValueError(
                f"Missing reference metrics: {domain}"
            )

        for r in range(4):

            actual = performance.loc[
                (performance["domain"] == domain)
                & (performance["round"] == r),
                "ndcg_at_10"
            ].mean()

            difference = abs(
                actual - reference[r]
            )

            if difference > 0.0001 + 1e-12:
                raise ValueError(
                    f"nDCG mismatch: {domain}, R{r}, "
                    f"{actual}, {reference[r]}"
                )

            rows.append({
                "domain": domain,
                "round": r,
                "calculated_ndcg_at_10": actual,
                "reference_ndcg_at_10": reference[r],
                "absolute_difference": difference,
                "status": "passed",
            })

    return pd.DataFrame(rows)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=BASE
    )

    parser.add_argument(
        "--experiment-dir",
        default=EXPERIMENT
    )

    parser.add_argument(
        "--expansion-file",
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
        "--n-resamples",
        type=int,
        default=10000
    )

    parser.add_argument(
        "--random-seed",
        type=int,
        default=42
    )

    args = parser.parse_args()

    if args.n_resamples < 1000:
        raise ValueError("Use at least 1000 resamples")

    root = args.base_dir / args.experiment_dir

    rng = np.random.default_rng(args.random_seed)

    qrels_path = args.base_dir / "ground_truth_qrels.csv"

    qrels = read_csv(qrels_path)

    if len(qrels) != 4137:
        raise ValueError("Unexpected qrels count")

    if not qrels["relevance"].eq(1).all():
        raise ValueError("Expected binary relevance")

    if qrels.duplicated(KEYS + ["doc_id"]).any():
        raise ValueError("Duplicate qrels")

    expected_keys = set(
        qrels[KEYS].itertuples(
            index=False,
            name=None
        )
    )

    domain_counts = (
        qrels[KEYS]
        .drop_duplicates()
        .groupby("domain")
        .size()
        .to_dict()
    )

    if domain_counts != DOMAINS:
        raise ValueError("Unexpected domain query counts")

    if len(expected_keys) != 749:
        raise ValueError("Expected 749 queries")

    metadata = {
        "dataset": "bright",
        "model": "Qwen3.6",
        "condition": "standard",
        "seed_ids": "0",
        "n_seeds": 1,
        "filtering_source": "recorded",
    }

    ci_rows = []
    test_rows = []
    source_files = [str(qrels_path)]

    def process(df, metrics, rounds, analysis, cutoff):

        validate_data(
            df,
            metrics,
            rounds,
            expected_keys
        )

        print(
            f"{analysis}, cutoff={cutoff}: "
            f"{len(df)} observations",
            flush=True
        )

        analyse_metrics(
            df,
            metrics,
            {
                **metadata,
                "analysis": analysis,
                "cutoff": cutoff,
            },
            rng,
            args.n_resamples,
            ci_rows,
            test_rows
        )

        print("Completed", flush=True)

    performance = calculate_performance(
        root, qrels, args.runs_dir
    )

    validate_data(
        performance,
        PERFORMANCE_METRICS,
        [0, 1, 2, 3],
        expected_keys
    )

    performance_validation = validate_performance(
        performance,
        args.runs_dir
    )

    for domain in DOMAINS:

        source_files.append(str(
            Path.home()
            / "project/Think_QE_IR2/bright/data/pyserini_qrels"
            / f"{domain}.tsv"
        ))

        for r in range(4):

            source_files.append(str(
                args.runs_dir
                / f"{domain}_Qwen3.6__batched_s0"
                / f"bm25-aug{r}_result_retrieval.trec"
            ))

    for domain in DOMAINS:
        source_files.append(str(
            args.runs_dir
            / f"{domain}_Qwen3.6__batched_s0"
            / "metrics_per_round.txt"
        ))

    print(
        "nDCG@10 validation:",
        len(performance_validation),
        "of 28 passed",
        flush=True
    )

    for cutoff in [5, 10]:

        process(
            performance,
            [f"ndcg_at_{cutoff}"],
            [0, 1, 2, 3],
            "retrieval_performance",
            cutoff
        )

    for cutoff in [5, 10]:

        path = (
            root
            / f"semantic_similarity_rel1_k{cutoff}"
            / "semantic_similarity_per_seed.csv"
        )

        semantic = read_csv(path)

        source_files.append(str(path))

        metrics = SEMANTIC_METRICS + [
            f"precision_at_{cutoff}",
            f"gold_recall_at_{cutoff}",
        ]

        process(
            semantic,
            metrics,
            [0, 1, 2, 3],
            "semantic_similarity",
            cutoff
        )

    path = (
        root
        / "gold_reachability_rel1_k5-10-100-1000"
        / "gold_reachability_per_seed.csv"
    )

    reachability = read_csv(path)

    source_files.append(str(path))

    if set(reachability["cutoff"]) != {5, 10, 100, 1000}:
        raise ValueError("Unexpected reachability cutoffs")

    for cutoff in [5, 10, 100, 1000]:

        subset = reachability.loc[
            reachability["cutoff"] == cutoff
        ].copy()

        process(
            subset,
            REACHABILITY_METRICS,
            [0, 1, 2, 3],
            "gold_reachability",
            cutoff
        )

    path = (
        root
        / "document_redundancy_trajectory_context5_filter-enabled"
        / "redundancy_per_seed.csv"
    )

    redundancy = read_csv(path)

    source_files.append(str(path))

    if "candidate_round" in redundancy.columns:
        if not (
            redundancy["candidate_round"]
            == redundancy["round"] - 1
        ).all():
            raise ValueError("Incorrect candidate alignment")

    process(
        redundancy,
        REDUNDANCY_METRICS,
        [1, 2, 3],
        "document_redundancy",
        5
    )

    expansion = read_csv(args.expansion_file)

    source_files.append(str(args.expansion_file))

    process(
        expansion,
        EXPANSION_METRICS,
        [1, 2, 3],
        "query_expansion",
        None
    )

    ci = pd.DataFrame(ci_rows)
    tests = pd.DataFrame(test_rows)

    tests["p_value_holm"] = np.nan

    families = [
        "dataset",
        "model",
        "analysis",
        "aggregation",
    ]

    for _, group in tests.groupby(families):

        tests.loc[
            group.index,
            "p_value_holm"
        ] = holm_correction(
            group["p_value"].to_numpy()
        )

    tests["significant_holm_005"] = (
        tests["p_value_holm"]
        .lt(0.05)
        .where(tests["p_value_holm"].notna())
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        root / "statistical_analysis" / timestamp
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    ci.to_csv(
        output_dir / "confidence_intervals.csv",
        index=False
    )

    tests.to_csv(
        output_dir / "paired_statistical_tests.csv",
        index=False
    )

    effect_columns = [
        "dataset",
        "model",
        "seed_ids",
        "aggregation",
        "analysis",
        "cutoff",
        "metric",
        "round_a",
        "round_b",
        "n_paired_queries",
        "n_paired_domains",
        "mean_difference",
        "difference_ci_lower",
        "difference_ci_upper",
        "cohens_dz",
    ]

    tests[effect_columns].to_csv(
        output_dir / "effect_sizes.csv",
        index=False
    )

    selected_metrics = [
        "overlap",
        "cross_similarity",
        "cross_distinct_ids",
        "semantic_novelty",
        "semantic_novelty_zero_filled",
        "new_gold",
        "cumulative_recall",
        "context_repetition_rate",
        "lexical_novelty",
        "bm25_query_words",
        "ndcg_at_10",
    ]

    summary = ci.loc[
        ci["metric"].isin(selected_metrics)
    ].copy()

    summary.to_csv(
        output_dir / "statistical_summary.csv",
        index=False
    )

    performance.to_csv(
        output_dir / "all_query_metrics.csv",
        index=False
    )

    performance_validation.to_csv(
        output_dir / "performance_validation.csv",
        index=False
    )

    config = {
        "dataset": "bright",
        "model": "Qwen3.6",
        "seeds": [0],
        "domains": DOMAINS,
        "queries": len(expected_keys),
        "source_files": source_files,
        "confidence_level": 0.95,
        "bootstrap_method": "percentile",
        "bootstrap_resampling_unit": "query_within_domain",
        "bootstrap_domain_sizes": "fixed_available_case_counts",
        "n_resamples": args.n_resamples,
        "random_seed": args.random_seed,
        "primary_aggregation": "macro",
        "secondary_aggregation": "pooled",
        "macro_weights": "equal_valid_domain_weights",
        "pooled_weights": "equal_valid_query_weights",
        "paired_test": "two_sided_monte_carlo_sign_flip",
        "multiple_testing": "Holm",
        "multiple_testing_families": families,
        "effect_size": "pooled_query_level_Cohens_dz",
        "std_definition": "pooled_query_level_sample_std",
        "missing_values": "available_cases_and_complete_pairs",
        "relevance_threshold": 1,
        "ndcg_gain": "binary_linear",
        "ndcg_evaluator": "jtreceval-0.0.5",
        "ndcg_per_query_precision": 4,
        "ndcg_ranking_order": "official_trec_eval",
        "ndcg_validation": "28_domain_round_means_at_10",
        "inference_scope": "fixed_seven_domains_seed_0",
        "timestamp": timestamp,
        "implementation_reference": (
            "retrieval_dynamics_comp/08_statistical_analysis.py"
        ),
    }

    with (output_dir / "config.json").open(
        "w", encoding="utf-8"
    ) as f:
        json.dump(config, f, indent=2)

    print("\nStatistical analysis completed")

    print("Confidence interval rows:", len(ci))
    print("Paired comparison rows:", len(tests))
    print("Valid statistical tests:", tests["p_value"].notna().sum())

    for aggregation in ["macro", "pooled"]:

        selected = tests.loc[
            tests["aggregation"] == aggregation
        ]

        print(
            f"{aggregation} significant after Holm:",
            selected["significant_holm_005"].sum()
        )

    display_columns = [
        "analysis",
        "cutoff",
        "metric",
        "round",
        "n_valid_queries",
        "mean",
        "ci_lower",
        "ci_upper",
    ]

    selected = summary.loc[
        (summary["aggregation"] == "macro")
        & summary["metric"].isin([
            "overlap",
            "lexical_novelty",
            "ndcg_at_10",
        ])
    ]

    print(
        selected[display_columns]
        .round(4)
        .to_string(index=False)
    )

    print(f"\nResults saved to: {output_dir}")


if __name__ == "__main__":
    main()
