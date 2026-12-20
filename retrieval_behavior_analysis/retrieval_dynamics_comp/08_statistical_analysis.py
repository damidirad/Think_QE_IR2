
import argparse
import json

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


EXPERIMENTS = [
    {
        "dataset": "dl19",
        "model": "Qwen3.8-27B",
        "seeds": [0, 1, 2],
        "n_queries": 43,
        "directory": (
            "dl19_Qwen3.8-27B_standard_k5_s0-1-2_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_context5_filter-enabled"
        ),
        "filtering_source": "reconstructed"
    },
    {
        "dataset": "dl19",
        "model": "Qwen3.6",
        "seeds": [0],
        "n_queries": 43,
        "directory": (
            "dl19_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_trajectory_context5_filter-enabled"
        ),
        "filtering_source": "recorded"
    },
    {
        "dataset": "dl20",
        "model": "Qwen3.6",
        "seeds": [0],
        "n_queries": 54,
        "directory": (
            "dl20_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_trajectory_context5_filter-enabled"
        ),
        "filtering_source": "recorded"
    }
]


SEMANTIC_METRICS = [
    "within_similarity",
    "cross_similarity",
    "cross_distinct_ids",
    "gold_similarity",
    "overlap",
    "semantic_novelty",
    "new_documents",
    "gold_hits",
    "precision_at_5",
    "gold_recall_at_5"
]


REACHABILITY_METRICS = [
    "current_gold",
    "new_gold",
    "retained_gold",
    "lost_gold",
    "recovered_gold",
    "cumulative_gold",
    "recall",
    "cumulative_recall"
]


REDUNDANCY_METRICS = [
    "inspected_candidates",
    "blacklist_rejections",
    "new_blacklist_additions",
    "total_rejected",
    "rejection_rate",
    "blacklist_size",
    "raw_top_k_history_overlap",
    "repeated_previous_context",
    "repeated_historical_context",
    "new_context_passages",
    "context_repetition_rate"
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
    "bm25_previous_round_jaccard"
]


PERFORMANCE_METRICS = [
    "ndcg_at_5",
    "ndcg_at_10"
]


def read_csv(path):

    if not path.is_file():
        raise FileNotFoundError(path)

    return pd.read_csv(
        path,
        dtype={"query_id": str}
    )


def validate_data(
    df,
    metrics,
    seeds,
    rounds,
    n_queries,
    expected_qids=None
):

    required = {
        "query_id",
        "seed",
        "round",
        *metrics
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.duplicated(
        ["query_id", "seed", "round"]
    ).any():
        raise ValueError("Duplicate observations")

    if set(df["seed"]) != set(seeds):
        raise ValueError("Unexpected seeds")

    if set(df["round"]) != set(rounds):
        raise ValueError("Unexpected rounds")

    qids = set(df["query_id"])

    if len(qids) != n_queries:
        raise ValueError("Unexpected query count")

    if expected_qids is not None and qids != expected_qids:
        raise ValueError("Query IDs do not match")

    expected = pd.MultiIndex.from_product(
        [sorted(qids), seeds, rounds],
        names=["query_id", "seed", "round"]
    )

    actual = pd.MultiIndex.from_frame(
        df[["query_id", "seed", "round"]]
    )

    if len(expected.difference(actual)):
        raise ValueError("Missing query-seed-round combinations")

    for metric in metrics:

        df[metric] = pd.to_numeric(
            df[metric],
            errors="raise"
        )

        if np.isinf(df[metric].to_numpy()).any():
            raise ValueError(
                f"Infinite values in {metric}"
            )

    return qids


def average_seeds(df, metrics):

    return (
        df.groupby(
            ["query_id", "round"],
            as_index=False
        )[metrics]
        .mean()
    )


def bootstrap_ci(values, rng, n_resamples):

    values = np.asarray(values, dtype=float)

    values = values[np.isfinite(values)]

    n = len(values)

    if n < 2:
        return np.nan, np.nan

    indices = rng.integers(
        0,
        n,
        size=(n_resamples, n)
    )

    bootstrap_means = values[indices].mean(axis=1)

    lower, upper = np.quantile(
        bootstrap_means,
        [0.025, 0.975]
    )

    return float(lower), float(upper)


def paired_permutation_test(
    differences,
    rng,
    n_resamples
):

    differences = np.asarray(
        differences,
        dtype=float
    )

    if len(differences) < 2:
        return np.nan

    observed = abs(differences.mean())

    signs = rng.choice(
        [-1, 1],
        size=(n_resamples, len(differences))
    )

    permuted = np.abs(
        (signs * differences).mean(axis=1)
    )

    extreme = np.sum(
        permuted >= observed - 1e-12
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

    return float(
        np.mean(differences) / sd
    )


def holm_correction(p_values):

    p_values = np.asarray(
        p_values,
        dtype=float
    )

    adjusted = np.full(
        len(p_values),
        np.nan
    )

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

        running_max = max(
            running_max,
            value
        )

        adjusted[index] = min(
            running_max,
            1.0
        )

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

    query_means = average_seeds(
        df,
        metrics
    )

    rounds = sorted(
        query_means["round"].unique()
    )

    n_total = query_means["query_id"].nunique()

    for metric in metrics:

        for r in rounds:

            values = (
                query_means.loc[
                    query_means["round"] == r,
                    metric
                ]
                .dropna()
                .to_numpy(dtype=float)
            )

            n = len(values)

            lower, upper = bootstrap_ci(
                values,
                rng,
                n_resamples
            )

            ci_rows.append({
                **metadata,
                "metric": metric,
                "round": int(r),
                "n_total_queries": n_total,
                "n_valid_queries": n,
                "n_missing_queries": n_total - n,
                "mean": (
                    float(values.mean())
                    if n else np.nan
                ),
                "std": (
                    float(values.std(ddof=1))
                    if n > 1 else np.nan
                ),
                "ci_lower": lower,
                "ci_upper": upper,
                "confidence_level": 0.95
            })

        pivot = query_means.pivot(
            index="query_id",
            columns="round",
            values=metric
        )

        comparisons = list(
            zip(rounds[:-1], rounds[1:])
        )

        if 0 in rounds and 3 in rounds:
            comparisons.append((0, 3))

        for r_a, r_b in comparisons:

            paired = pivot[
                [r_a, r_b]
            ].dropna()

            differences = (
                paired[r_b] - paired[r_a]
            ).to_numpy(dtype=float)

            n = len(differences)

            lower, upper = bootstrap_ci(
                differences,
                rng,
                n_resamples
            )

            p_value = paired_permutation_test(
                differences,
                rng,
                n_resamples
            )

            test_rows.append({
                **metadata,
                "metric": metric,
                "round_a": int(r_a),
                "round_b": int(r_b),
                "n_total_queries": n_total,
                "n_paired_queries": n,
                "mean_a_paired": (
                    float(paired[r_a].mean())
                    if n else np.nan
                ),
                "mean_b_paired": (
                    float(paired[r_b].mean())
                    if n else np.nan
                ),
                "mean_difference": (
                    float(differences.mean())
                    if n else np.nan
                ),
                "difference_ci_lower": lower,
                "difference_ci_upper": upper,
                "cohens_dz": cohens_dz(
                    differences
                ),
                "n_increased": int(
                    np.sum(differences > 0)
                ),
                "n_decreased": int(
                    np.sum(differences < 0)
                ),
                "n_unchanged": int(
                    np.sum(differences == 0)
                ),
                "p_value": p_value
            })


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0915/retrieval_analysis"
        )
    )

    parser.add_argument(
        "--expansion-file",
        type=Path,
        default=None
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

    parser.add_argument(
        "--official-ndcg-dir",
        type=Path,
        default=None
    )

    args = parser.parse_args()

    if args.n_resamples < 1000:
        raise ValueError(
            "Use at least 1000 resamples"
        )

    base = args.base_dir

    official_ndcg_dir = (
        args.official_ndcg_dir
        or base / "official_ndcg" / "20261209_145424_242294"
    ).resolve()

    for dataset in ["dl19", "dl20"]:
        required = official_ndcg_dir / f"{dataset}_all_query_metrics.csv"

        if not required.is_file():
            raise FileNotFoundError(required)

    rng = np.random.default_rng(
        args.random_seed
    )

    expansion_path = (
        args.expansion_file
        or base
        / "query_expansion_analysis"
        / "Qwen3.6_s0_20261207_051422_863512"
        / "query_expansion_per_round.csv"
    )

    expansion_df = read_csv(
        expansion_path
    )

    ci_rows = []
    test_rows = []
    source_files = [str(expansion_path)]

    for exp in EXPERIMENTS:

        root = base / exp["directory"]

        print(
            f"\nProcessing {exp['dataset']} "
            f"{exp['model']}"
        )

        metadata = {
            "dataset": exp["dataset"],
            "model": exp["model"],
            "condition": "standard",
            "seed_ids": ",".join(
                map(str, exp["seeds"])
            ),
            "n_seeds": len(exp["seeds"]),
            "filtering_source": exp[
                "filtering_source"
            ]
        }

        semantic_path = (
            root
            / "semantic_similarity_rel2"
            / "semantic_similarity_per_seed.csv"
        )

        semantic = read_csv(semantic_path)

        source_files.append(
            str(semantic_path)
        )

        qids = validate_data(
            semantic,
            SEMANTIC_METRICS,
            exp["seeds"],
            [0, 1, 2, 3],
            exp["n_queries"]
        )

        analyse_metrics(
            semantic,
            SEMANTIC_METRICS,
            {
                **metadata,
                "analysis": "semantic_similarity",
                "cutoff": 5
            },
            rng,
            args.n_resamples,
            ci_rows,
            test_rows
        )

        print("Semantic similarity: completed")

        reachability_path = (
            root
            / "gold_reachability_rel2_k5-10-100-1000"
            / "gold_reachability_per_seed.csv"
        )

        reachability = read_csv(
            reachability_path
        )

        source_files.append(
            str(reachability_path)
        )

        if set(reachability["cutoff"]) != {
            5, 10, 100, 1000
        }:
            raise ValueError(
                "Unexpected reachability cutoffs"
            )

        for cutoff in [5, 10, 100, 1000]:

            subset = reachability.loc[
                reachability["cutoff"] == cutoff
            ].copy()

            validate_data(
                subset,
                REACHABILITY_METRICS,
                exp["seeds"],
                [0, 1, 2, 3],
                exp["n_queries"],
                qids
            )

            analyse_metrics(
                subset,
                REACHABILITY_METRICS,
                {
                    **metadata,
                    "analysis": "gold_reachability",
                    "cutoff": cutoff
                },
                rng,
                args.n_resamples,
                ci_rows,
                test_rows
            )

        print("Gold reachability: completed")

        redundancy_path = (
            root
            / exp["redundancy_directory"]
            / "redundancy_per_seed.csv"
        )

        redundancy = read_csv(
            redundancy_path
        )

        source_files.append(
            str(redundancy_path)
        )

        validate_data(
            redundancy,
            REDUNDANCY_METRICS,
            exp["seeds"],
            [1, 2, 3],
            exp["n_queries"],
            qids
        )

        if not (
            redundancy["candidate_round"]
            == redundancy["round"] - 1
        ).all():
            raise ValueError(
                "Incorrect candidate round alignment"
            )

        analyse_metrics(
            redundancy,
            REDUNDANCY_METRICS,
            {
                **metadata,
                "analysis": "document_redundancy",
                "cutoff": 5
            },
            rng,
            args.n_resamples,
            ci_rows,
            test_rows
        )

        print("Document redundancy: completed")

        if exp["model"] == "Qwen3.6":

            expansion = expansion_df.loc[
                (
                    expansion_df["dataset"]
                    == exp["dataset"]
                )
                & (
                    expansion_df["model"]
                    == exp["model"]
                )
                & (expansion_df["seed"] == 0)
            ].copy()

            validate_data(
                expansion,
                EXPANSION_METRICS,
                [0],
                [1, 2, 3],
                exp["n_queries"],
                qids
            )

            analyse_metrics(
                expansion,
                EXPANSION_METRICS,
                {
                    **metadata,
                    "analysis": "query_expansion",
                    "cutoff": None
                },
                rng,
                args.n_resamples,
                ci_rows,
                test_rows
            )

            print("Query expansions: completed")

        performance_path = (
            official_ndcg_dir
            / f"{exp['dataset']}_all_query_metrics.csv"
        )

        performance = read_csv(
            performance_path
        )

        source_files.append(
            str(performance_path)
        )

        if "seed" not in performance.columns:
            performance["seed"] = 0

        validate_data(
            performance,
            PERFORMANCE_METRICS,
            [0],
            [0, 1, 2, 3],
            exp["n_queries"],
            qids
        )

        for metric, cutoff in [
            ("ndcg_at_5", 5),
            ("ndcg_at_10", 10)
        ]:

            analyse_metrics(
                performance,
                [metric],
                {
                    **metadata,
                    "seed_ids": "0",
                    "n_seeds": 1,
                    "analysis": "retrieval_performance",
                    "cutoff": cutoff
                },
                rng,
                args.n_resamples,
                ci_rows,
                test_rows
            )

        print("Retrieval performance: completed")

    ci = pd.DataFrame(ci_rows)

    tests = pd.DataFrame(test_rows)

    tests["p_value_holm"] = np.nan

    families = [
        "dataset",
        "model",
        "analysis"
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
        .where(
            tests["p_value_holm"].notna()
        )
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        base
        / "statistical_analysis"
        / timestamp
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
        "analysis",
        "cutoff",
        "metric",
        "round_a",
        "round_b",
        "n_paired_queries",
        "mean_difference",
        "difference_ci_lower",
        "difference_ci_upper",
        "cohens_dz"
    ]

    tests[effect_columns].to_csv(
        output_dir / "effect_sizes.csv",
        index=False
    )

    selected_metrics = [
        "overlap",
        "cross_similarity",
        "semantic_novelty",
        "new_gold",
        "cumulative_recall",
        "context_repetition_rate",
        "lexical_novelty",
        "bm25_query_words",
        "ndcg_at_10"
    ]

    summary = ci.loc[
        ci["metric"].isin(selected_metrics)
    ].copy()

    summary.to_csv(
        output_dir / "statistical_summary.csv",
        index=False
    )

    config = {
        "experiments": EXPERIMENTS,
        "source_files": source_files,
        "confidence_level": 0.95,
        "bootstrap_method": "percentile",
        "bootstrap_resampling_unit": "query",
        "n_resamples": args.n_resamples,
        "random_seed": args.random_seed,
        "seed_aggregation": (
            "mean_of_available_seed_values_per_query"
        ),
        "paired_test": (
            "two_sided_monte_carlo_sign_flip"
        ),
        "multiple_testing": "Holm",
        "multiple_testing_families": families,
        "effect_size": "Cohens_dz",
        "missing_values": (
            "available_case_means_and_complete_pairs"
        ),
        "ndcg_gain": "linear",
        "ndcg_evaluator": "official_trec_eval",
        "ndcg_per_query_precision": 4,
        "official_ndcg_directory": str(official_ndcg_dir),
        "ndcg_seeds": [0],
        "timestamp": timestamp
    }

    with (
        output_dir / "config.json"
    ).open("w", encoding="utf-8") as f:

        json.dump(
            config,
            f,
            indent=2
        )

    print("\nStatistical analysis completed")

    print(
        f"Confidence interval rows: {len(ci)}"
    )

    print(
        f"Paired comparison rows: {len(tests)}"
    )

    print(
        "Valid statistical tests:",
        tests["p_value"].notna().sum()
    )

    print(
        "Significant after Holm correction:",
        tests["significant_holm_005"].sum()
    )

    display_columns = [
        "dataset",
        "model",
        "metric",
        "round",
        "n_valid_queries",
        "mean",
        "ci_lower",
        "ci_upper"
    ]

    print("\nDocument overlap")

    print(
        ci.loc[
            ci["metric"] == "overlap",
            display_columns
        ].round(4).to_string(index=False)
    )

    print("\nLexical novelty")

    print(
        ci.loc[
            ci["metric"] == "lexical_novelty",
            display_columns
        ].round(4).to_string(index=False)
    )

    print(f"\nResults saved to: {output_dir}")


# Restrict analysis to the final Qwen3.6 API experiments.
# Earlier Qwen3.8 configurations are excluded from reported results.
EXPERIMENTS = [
    exp for exp in EXPERIMENTS
    if exp["model"] == "Qwen3.6"
]

assert len(EXPERIMENTS) == 2
assert {exp["dataset"] for exp in EXPERIMENTS} == {"dl19", "dl20"}


if __name__ == "__main__":
    main()
