
import argparse
import json

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr


EXPERIMENTS = [
    {
        "dataset": "dl19",
        "model": "Qwen3.8-27B",
        "directory": (
            "dl19_Qwen3.8-27B_standard_k5_s0-1-2_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_context5_filter-enabled"
        ),
        "n_queries": 43
    },
    {
        "dataset": "dl19",
        "model": "Qwen3.6",
        "directory": (
            "dl19_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_trajectory_context5_filter-enabled"
        ),
        "n_queries": 43
    },
    {
        "dataset": "dl20",
        "model": "Qwen3.6",
        "directory": (
            "dl20_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
        "redundancy_directory": (
            "document_redundancy_trajectory_context5_filter-enabled"
        ),
        "n_queries": 54
    }
]


SEMANTIC_FEATURES = [
    "within_similarity",
    "cross_similarity",
    "cross_distinct_ids",
    "overlap",
    "semantic_novelty",
    "new_documents"
]


REDUNDANCY_FEATURES = [
    "inspected_candidates",
    "rejection_rate",
    "context_repetition_rate",
    "new_context_passages"
]


EXPANSION_FEATURES = [
    "lexical_novelty",
    "new_expansion_terms",
    "bm25_query_words",
    "bm25_previous_round_jaccard"
]


OUTCOMES = [
    "future_ndcg_gain",
    "future_new_gold_at_5",
    "future_new_gold_at_1000"
]


KEYS = ["query_id", "round"]


def read_csv(path):

    if not path.is_file():
        raise FileNotFoundError(path)

    return pd.read_csv(
        path,
        dtype={"query_id": str}
    )


def seed_zero(df):

    if "seed" in df.columns:
        df = df.loc[df["seed"] == 0].copy()

    return df


def validate(df, rounds, n_queries, qids=None):

    if df.duplicated(KEYS).any():
        raise ValueError("Duplicate query-round observations")

    if set(df["round"]) != set(rounds):
        raise ValueError("Unexpected rounds")

    actual_qids = set(df["query_id"])

    if len(actual_qids) != n_queries:
        raise ValueError("Unexpected query count")

    if qids is not None and actual_qids != qids:
        raise ValueError("Query IDs do not match")

    expected = pd.MultiIndex.from_product(
        [sorted(actual_qids), rounds],
        names=KEYS
    )

    actual = pd.MultiIndex.from_frame(
        df[KEYS]
    )

    if len(expected.difference(actual)):
        raise ValueError("Missing query-round observations")

    return actual_qids


def merge_one_to_one(left, right):

    return left.merge(
        right,
        on=KEYS,
        how="left",
        validate="one_to_one"
    )


def load_experiment(base, exp, expansion_df, official_ndcg_dir):

    root = base / exp["directory"]

    semantic = seed_zero(
        read_csv(
            root
            / "semantic_similarity_rel2"
            / "semantic_similarity_per_seed.csv"
        )
    )

    qids = validate(
        semantic,
        [0, 1, 2, 3],
        exp["n_queries"]
    )

    data = semantic[
        KEYS + SEMANTIC_FEATURES
    ].copy()

    redundancy = seed_zero(
        read_csv(
            root
            / exp["redundancy_directory"]
            / "redundancy_per_seed.csv"
        )
    )

    validate(
        redundancy,
        [1, 2, 3],
        exp["n_queries"],
        qids
    )

    if not (
        redundancy["candidate_round"]
        == redundancy["round"] - 1
    ).all():
        raise ValueError("Incorrect filtering round alignment")

    data = merge_one_to_one(
        data,
        redundancy[KEYS + REDUNDANCY_FEATURES]
    )

    if exp["model"] == "Qwen3.6":

        expansion = expansion_df.loc[
            (expansion_df["dataset"] == exp["dataset"])
            & (expansion_df["model"] == exp["model"])
            & (expansion_df["seed"] == 0)
        ].copy()

        validate(
            expansion,
            [1, 2, 3],
            exp["n_queries"],
            qids
        )

        data = merge_one_to_one(
            data,
            expansion[KEYS + EXPANSION_FEATURES]
        )

    else:

        for feature in EXPANSION_FEATURES:
            data[feature] = np.nan

    reachability = seed_zero(
        read_csv(
            root
            / "gold_reachability_rel2_k5-10-100-1000"
            / "gold_reachability_per_seed.csv"
        )
    )

    for cutoff in [5, 1000]:

        subset = reachability.loc[
            reachability["cutoff"] == cutoff,
            KEYS + ["new_gold"]
        ].copy()

        validate(
            subset,
            [0, 1, 2, 3],
            exp["n_queries"],
            qids
        )

        subset = subset.rename(
            columns={
                "new_gold": f"new_gold_at_{cutoff}"
            }
        )

        data = merge_one_to_one(
            data,
            subset
        )

    performance = read_csv(
        official_ndcg_dir
        / f"{exp['dataset']}_all_query_metrics.csv"
    )

    performance = seed_zero(performance)

    validate(
        performance,
        [0, 1, 2, 3],
        exp["n_queries"],
        qids
    )

    data = merge_one_to_one(
        data,
        performance[KEYS + ["ndcg_at_10"]]
    )

    data = data.sort_values(
        ["query_id", "round"]
    ).reset_index(drop=True)

    grouped = data.groupby("query_id")

    data["future_round"] = grouped[
        "round"
    ].shift(-1)

    data["future_ndcg"] = grouped[
        "ndcg_at_10"
    ].shift(-1)

    data["future_ndcg_gain"] = (
        data["future_ndcg"]
        - data["ndcg_at_10"]
    )

    for cutoff in [5, 1000]:

        data[f"future_new_gold_at_{cutoff}"] = (
            grouped[f"new_gold_at_{cutoff}"]
            .shift(-1)
        )

    data = data.loc[
        data["round"].isin([1, 2])
    ].copy()

    if not (
        data["future_round"] == data["round"] + 1
    ).all():
        raise ValueError("Incorrect future round alignment")

    if data[OUTCOMES].isna().any().any():
        raise ValueError("Missing future outcomes")

    if len(data) != exp["n_queries"] * 2:
        raise ValueError("Unexpected prediction observations")

    data["dataset"] = exp["dataset"]
    data["model"] = exp["model"]
    data["seed"] = 0

    return data


def spearman_bootstrap(x, y, rng, n_resamples):

    n = len(x)

    if n < 5:
        return np.nan, np.nan, 0

    indices = rng.integers(
        0,
        n,
        size=(n_resamples, n)
    )

    x_rank = rankdata(
        x[indices],
        axis=1
    )

    y_rank = rankdata(
        y[indices],
        axis=1
    )

    x_rank -= x_rank.mean(
        axis=1,
        keepdims=True
    )

    y_rank -= y_rank.mean(
        axis=1,
        keepdims=True
    )

    numerator = np.sum(
        x_rank * y_rank,
        axis=1
    )

    denominator = np.sqrt(
        np.sum(x_rank ** 2, axis=1)
        * np.sum(y_rank ** 2, axis=1)
    )

    valid = denominator > 0

    correlations = (
        numerator[valid]
        / denominator[valid]
    )

    if not len(correlations):
        return np.nan, np.nan, 0

    lower, upper = np.quantile(
        correlations,
        [0.025, 0.975]
    )

    return (
        float(lower),
        float(upper),
        int(valid.sum())
    )


def permutation_pvalue(x, y, rng, n_resamples):

    x_rank = rankdata(x).astype(float)
    y_rank = rankdata(y).astype(float)

    x_rank -= x_rank.mean()
    y_rank -= y_rank.mean()

    denominator = (
        np.linalg.norm(x_rank)
        * np.linalg.norm(y_rank)
    )

    if denominator == 0:
        return np.nan

    observed = abs(
        np.dot(x_rank, y_rank)
        / denominator
    )

    indices = np.argsort(
        rng.random((n_resamples, len(x))),
        axis=1
    )

    permuted = np.abs(
        np.sum(
            x_rank * y_rank[indices],
            axis=1
        ) / denominator
    )

    return float(
        (np.sum(permuted >= observed - 1e-12) + 1)
        / (n_resamples + 1)
    )


def holm_correction(values):

    values = np.asarray(
        values,
        dtype=float
    )

    adjusted = np.full(
        len(values),
        np.nan
    )

    valid = np.flatnonzero(
        np.isfinite(values)
    )

    ordered = valid[
        np.argsort(values[valid])
    ]

    running_max = 0.0

    for rank, index in enumerate(ordered):

        corrected = (
            len(ordered) - rank
        ) * values[index]

        running_max = max(
            running_max,
            corrected
        )

        adjusted[index] = min(
            running_max,
            1.0
        )

    return adjusted


def correlation_analysis(
    data,
    rng,
    n_resamples
):

    rows = []

    features = (
        SEMANTIC_FEATURES
        + REDUNDANCY_FEATURES
        + EXPANSION_FEATURES
    )

    for keys, group in data.groupby(
        ["dataset", "model", "round"]
    ):

        dataset, model, current_round = keys

        for feature in features:

            for outcome in OUTCOMES:

                subset = group[
                    [feature, outcome]
                ].dropna()

                x = subset[feature].to_numpy(
                    dtype=float
                )

                y = subset[outcome].to_numpy(
                    dtype=float
                )

                n = len(subset)

                rho = np.nan
                p_value = np.nan
                lower = np.nan
                upper = np.nan
                valid_bootstraps = 0

                if (
                    n >= 5
                    and len(np.unique(x)) > 1
                    and len(np.unique(y)) > 1
                ):

                    rho = float(
                        spearmanr(x, y).statistic
                    )

                    p_value = permutation_pvalue(
                        x,
                        y,
                        rng,
                        n_resamples
                    )

                    (
                        lower,
                        upper,
                        valid_bootstraps
                    ) = spearman_bootstrap(
                        x,
                        y,
                        rng,
                        n_resamples
                    )

                rows.append({
                    "dataset": dataset,
                    "model": model,
                    "seed": 0,
                    "current_round": current_round,
                    "future_round": current_round + 1,
                    "feature": feature,
                    "outcome": outcome,
                    "n_total_queries": len(group),
                    "n_valid_queries": n,
                    "spearman_rho": rho,
                    "ci_lower": lower,
                    "ci_upper": upper,
                    "valid_bootstraps": valid_bootstraps,
                    "p_value": p_value
                })

    result = pd.DataFrame(rows)

    result["p_value_holm"] = np.nan

    for _, group in result.groupby(
        ["dataset", "model"]
    ):

        result.loc[
            group.index,
            "p_value_holm"
        ] = holm_correction(
            group["p_value"].to_numpy()
        )

    return result


def threshold_analysis(data):

    rows = []

    for keys, group in data.groupby(
        ["dataset", "model", "round"]
    ):

        dataset, model, current_round = keys

        group = group.dropna(
            subset=["overlap"]
        )

        for threshold in [0.6, 0.8, 1.0]:

            stop = group["overlap"] >= threshold

            stopped = group.loc[stop]
            continued = group.loc[~stop]

            gains = stopped[
                "future_ndcg_gain"
            ]

            rows.append({
                "dataset": dataset,
                "model": model,
                "seed": 0,
                "current_round": current_round,
                "future_round": current_round + 1,
                "overlap_threshold": threshold,
                "n_queries": len(group),
                "n_would_stop": len(stopped),
                "n_would_continue": len(continued),
                "stop_rate": (
                    len(stopped) / len(group)
                    if len(group) else np.nan
                ),
                "mean_future_gain_stopped": (
                    gains.mean()
                ),
                "mean_future_gain_continued": (
                    continued["future_ndcg_gain"].mean()
                ),
                "n_stopped_with_positive_gain": int(
                    (gains > 1e-12).sum()
                ),
                "n_stopped_with_gain_above_001": int(
                    (gains > 0.01).sum()
                ),
                "mean_future_new_gold_stopped_at_1000": (
                    stopped["future_new_gold_at_1000"].mean()
                ),
                "mean_policy_ndcg_difference": (
                    -gains.sum() / len(group)
                    if len(group) else np.nan
                )
            })

    return pd.DataFrame(rows)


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
        raise ValueError("Use at least 1000 resamples")

    base = args.base_dir

    official_ndcg_dir = (
        args.official_ndcg_dir
        or base / "official_ndcg" / "20261209_145424_242294"
    ).resolve()

    for dataset in ["dl19", "dl20"]:
        required = official_ndcg_dir / f"{dataset}_all_query_metrics.csv"

        if not required.is_file():
            raise FileNotFoundError(required)

    expansion_path = (
        args.expansion_file
        or base
        / "query_expansion_analysis"
        / "Qwen3.6_s0_20261207_051422_863512"
        / "query_expansion_per_round.csv"
    )

    expansion_df = read_csv(expansion_path)

    rng = np.random.default_rng(
        args.random_seed
    )

    frames = []

    for exp in EXPERIMENTS:

        frame = load_experiment(
            base,
            exp,
            expansion_df,
            official_ndcg_dir
        )

        frames.append(frame)

        print(
            f"{exp['dataset']} "
            f"{exp['model']}: "
            f"{len(frame)} observations"
        )

    data = pd.concat(
        frames,
        ignore_index=True
    )

    correlations = correlation_analysis(
        data,
        rng,
        args.n_resamples
    )

    thresholds = threshold_analysis(data)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        base
        / "convergence_future_gains"
        / timestamp
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    data.to_csv(
        output_dir / "future_gain_per_query.csv",
        index=False
    )

    correlations.to_csv(
        output_dir / "spearman_correlations.csv",
        index=False
    )

    thresholds.to_csv(
        output_dir / "overlap_threshold_analysis.csv",
        index=False
    )

    config = {
        "experiments": EXPERIMENTS,
        "seed": 0,
        "current_rounds": [1, 2],
        "future_rounds": [2, 3],
        "expansion_file": str(expansion_path),
        "n_resamples": args.n_resamples,
        "random_seed": args.random_seed,
        "correlation": "Spearman",
        "confidence_level": 0.95,
        "bootstrap_unit": "query",
        "p_value_method": "two_sided_permutation",
        "multiple_testing": "Holm",
        "testing_family": [
            "dataset",
            "model"
        ],
        "overlap_thresholds": [0.6, 0.8, 1.0],
        "threshold_analysis": (
            "exploratory_one_step_offline_replay"
        ),
        "ndcg_gain": "linear",
        "ndcg_evaluator": "official_trec_eval",
        "ndcg_per_query_precision": 4,
        "official_ndcg_directory": str(official_ndcg_dir),
        "timestamp": timestamp
    }

    with (
        output_dir / "config.json"
    ).open("w", encoding="utf-8") as f:

        json.dump(config, f, indent=2)

    print("\nAnalysis completed")

    print(f"Observations: {len(data)}")

    print(
        "Valid correlations:",
        correlations["spearman_rho"].notna().sum()
    )

    print(
        "Significant after Holm correction:",
        (correlations["p_value_holm"] < 0.05).sum()
    )

    selected = correlations.loc[
        (
            correlations["feature"].isin([
                "overlap",
                "cross_similarity",
                "lexical_novelty"
            ])
        )
        & (
            correlations["outcome"]
            == "future_ndcg_gain"
        )
    ]

    columns = [
        "dataset",
        "model",
        "current_round",
        "feature",
        "n_valid_queries",
        "spearman_rho",
        "ci_lower",
        "ci_upper",
        "p_value_holm"
    ]

    print("\nConvergence versus future nDCG gain")

    print(
        selected[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\nOverlap threshold analysis")

    print(
        thresholds[
            [
                "dataset",
                "model",
                "current_round",
                "overlap_threshold",
                "n_would_stop",
                "stop_rate",
                "mean_future_gain_stopped",
                "n_stopped_with_positive_gain",
                "mean_policy_ndcg_difference"
            ]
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
