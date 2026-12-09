import argparse
import importlib.util
import json

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr


BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

EXPERIMENT = "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108
}

DL_SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "retrieval_dynamics_comp"
    / "09_convergence_future_gains.py"
)

spec = importlib.util.spec_from_file_location(
    "dl_convergence", DL_SCRIPT
)

dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)

SEMANTIC_FEATURES = dl.SEMANTIC_FEATURES
REDUNDANCY_FEATURES = dl.REDUNDANCY_FEATURES
EXPANSION_FEATURES = dl.EXPANSION_FEATURES
OUTCOMES = dl.OUTCOMES

FEATURES = (
    SEMANTIC_FEATURES
    + REDUNDANCY_FEATURES
    + EXPANSION_FEATURES
)

QUERY_KEYS = ["domain", "query_id"]
KEYS = QUERY_KEYS + ["round"]


def read_csv(path):

    if not path.is_file():
        raise FileNotFoundError(path)

    return pd.read_csv(
        path,
        dtype={"query_id": str}
    )


def validate(df, rounds, expected_keys=None):

    required = set(KEYS + ["seed"])

    if not required.issubset(df.columns):
        raise ValueError(
            f"Missing columns: {required - set(df.columns)}"
        )

    if set(df["seed"]) != {0}:
        raise ValueError("Unexpected seeds")

    if df.duplicated(KEYS).any():
        raise ValueError("Duplicate query-round observations")

    if set(df["round"]) != set(rounds):
        raise ValueError("Unexpected rounds")

    queries = df[QUERY_KEYS].drop_duplicates()

    counts = queries.groupby("domain").size().to_dict()

    if counts != DOMAINS:
        raise ValueError(f"Incorrect domain counts: {counts}")

    query_keys = set(
        queries.itertuples(index=False, name=None)
    )

    if expected_keys is not None:

        if query_keys != expected_keys:
            raise ValueError("Query identity mismatch")

    expected = {
        (domain, qid, r)
        for domain, qid in query_keys
        for r in rounds
    }

    actual = set(
        df[KEYS].itertuples(index=False, name=None)
    )

    if expected != actual:
        raise ValueError("Missing or unexpected observations")

    if "dataset" in df.columns:

        if set(df["dataset"]) != {"bright"}:
            raise ValueError("Unexpected dataset")

    if "model" in df.columns:

        if set(df["model"]) != {"Qwen3.6"}:
            raise ValueError("Unexpected model")

    return query_keys


def merge(left, right):

    return left.merge(
        right,
        on=KEYS,
        how="left",
        validate="one_to_one"
    )


def load_data(root, performance_file, expansion_file):

    semantic = read_csv(
        root
        / "semantic_similarity_rel1_k5"
        / "semantic_similarity_per_seed.csv"
    )

    qids = validate(semantic, [0, 1, 2, 3])

    data = semantic[
        KEYS + SEMANTIC_FEATURES
    ].copy()

    redundancy = read_csv(
        root
        / "document_redundancy_trajectory_context5_filter-enabled"
        / "redundancy_per_seed.csv"
    )

    validate(redundancy, [1, 2, 3], qids)

    if "candidate_round" in redundancy.columns:

        if not (
            redundancy["candidate_round"]
            == redundancy["round"] - 1
        ).all():
            raise ValueError("Incorrect filtering alignment")

    data = merge(
        data,
        redundancy[KEYS + REDUNDANCY_FEATURES]
    )

    expansion = read_csv(expansion_file)

    validate(expansion, [1, 2, 3], qids)

    data = merge(
        data,
        expansion[KEYS + EXPANSION_FEATURES]
    )

    reachability = read_csv(
        root
        / "gold_reachability_rel1_k5-10-100-1000"
        / "gold_reachability_per_seed.csv"
    )

    for cutoff in [5, 1000]:

        subset = reachability.loc[
            reachability["cutoff"] == cutoff
        ].copy()

        validate(subset, [0, 1, 2, 3], qids)

        subset = subset[
            KEYS + ["new_gold"]
        ].rename(
            columns={
                "new_gold": f"new_gold_at_{cutoff}"
            }
        )

        data = merge(data, subset)

    performance = read_csv(performance_file)

    validate(performance, [0, 1, 2, 3], qids)

    if not performance["ndcg_at_10"].between(0, 1).all():
        raise ValueError("Invalid nDCG values")

    data = merge(
        data,
        performance[KEYS + ["ndcg_at_10"]]
    )

    data = data.sort_values(
        QUERY_KEYS + ["round"]
    ).reset_index(drop=True)

    grouped = data.groupby(QUERY_KEYS)

    data["future_round"] = grouped["round"].shift(-1)

    data["future_ndcg"] = grouped["ndcg_at_10"].shift(-1)

    data["future_ndcg_gain"] = (
        data["future_ndcg"] - data["ndcg_at_10"]
    )

    for cutoff in [5, 1000]:

        data[f"future_new_gold_at_{cutoff}"] = (
            grouped[f"new_gold_at_{cutoff}"].shift(-1)
        )

    data = data.loc[
        data["round"].isin([1, 2])
    ].copy()

    if not (
        data["future_round"] == data["round"] + 1
    ).all():
        raise ValueError("Incorrect future-round alignment")

    if data[OUTCOMES].isna().any().any():
        raise ValueError("Missing future outcomes")

    if len(data) != 1498:
        raise ValueError("Expected 1498 observations")

    for column in FEATURES + OUTCOMES:

        data[column] = pd.to_numeric(
            data[column],
            errors="raise"
        ).astype(float)

        if np.isinf(data[column]).any():
            raise ValueError(f"Infinite values: {column}")

    data["dataset"] = "bright"
    data["model"] = "Qwen3.6"
    data["seed"] = 0

    return data


def rank_correlation(x, y):

    xr = rankdata(x, axis=1)
    yr = rankdata(y, axis=1)

    xr -= xr.mean(axis=1, keepdims=True)
    yr -= yr.mean(axis=1, keepdims=True)

    numerator = np.sum(xr * yr, axis=1)

    denominator = np.sqrt(
        np.sum(xr ** 2, axis=1)
        * np.sum(yr ** 2, axis=1)
    )

    return np.divide(
        numerator,
        denominator,
        out=np.full(len(x), np.nan),
        where=denominator > 0
    )


def domain_resamples(x, y, rng, n_resamples):

    n = len(x)

    indices = rng.integers(
        0, n, size=(n_resamples, n)
    )

    bootstrap = rank_correlation(
        x[indices],
        y[indices]
    )

    xr = rankdata(x).astype(float)
    yr = rankdata(y).astype(float)

    xr -= xr.mean()
    yr -= yr.mean()

    denominator = (
        np.linalg.norm(xr)
        * np.linalg.norm(yr)
    )

    permutations = np.argsort(
        rng.random((n_resamples, n)),
        axis=1
    )

    permuted = np.sum(
        xr * yr[permutations],
        axis=1
    ) / denominator

    return bootstrap, permuted


def correlation_analysis(data, rng, n_resamples):

    macro_rows = []
    domain_rows = []

    for current_round, group in data.groupby("round"):

        for feature in FEATURES:

            for outcome in OUTCOMES:

                domain_rhos = []
                bootstraps = []
                permutations = []
                n_valid = 0
                n_used = 0

                for domain, subset in group.groupby("domain"):

                    pairs = subset[
                        [feature, outcome]
                    ].dropna()

                    x = pairs[feature].to_numpy(dtype=float)
                    y = pairs[outcome].to_numpy(dtype=float)

                    n = len(pairs)
                    n_valid += n

                    rho = np.nan

                    if (
                        n >= 5
                        and len(np.unique(x)) > 1
                        and len(np.unique(y)) > 1
                    ):

                        rho = float(
                            spearmanr(x, y).statistic
                        )

                        bootstrap, permuted = domain_resamples(
                            x, y, rng, n_resamples
                        )

                        domain_rhos.append(rho)
                        bootstraps.append(bootstrap)
                        permutations.append(permuted)

                        n_used += n

                    domain_rows.append({
                        "dataset": "bright",
                        "model": "Qwen3.6",
                        "seed": 0,
                        "domain": domain,
                        "current_round": current_round,
                        "future_round": current_round + 1,
                        "feature": feature,
                        "outcome": outcome,
                        "n_total_queries": len(subset),
                        "n_valid_queries": n,
                        "spearman_rho": rho
                    })

                rho = np.nan
                lower = np.nan
                upper = np.nan
                p_value = np.nan
                valid_bootstraps = 0

                if domain_rhos:

                    rho = float(np.mean(domain_rhos))

                    boot = np.vstack(bootstraps)

                    valid = np.isfinite(boot).all(axis=0)

                    macro_boot = boot[:, valid].mean(axis=0)

                    valid_bootstraps = len(macro_boot)

                    if valid_bootstraps:

                        lower, upper = np.quantile(
                            macro_boot,
                            [0.025, 0.975]
                        )

                    macro_permuted = np.vstack(
                        permutations
                    ).mean(axis=0)

                    p_value = (
                        np.sum(
                            np.abs(macro_permuted)
                            >= abs(rho) - 1e-12
                        ) + 1
                    ) / (n_resamples + 1)

                macro_rows.append({
                    "dataset": "bright",
                    "model": "Qwen3.6",
                    "seed": 0,
                    "aggregation": "macro_within_domain",
                    "current_round": current_round,
                    "future_round": current_round + 1,
                    "feature": feature,
                    "outcome": outcome,
                    "n_total_queries": len(group),
                    "n_valid_queries": n_valid,
                    "n_queries_used": n_used,
                    "n_valid_domains": len(domain_rhos),
                    "spearman_rho": rho,
                    "ci_lower": lower,
                    "ci_upper": upper,
                    "valid_bootstraps": valid_bootstraps,
                    "p_value": p_value
                })

        print(
            f"Correlation analysis completed: R{current_round}",
            flush=True
        )

    macro = pd.DataFrame(macro_rows)

    macro["p_value_holm"] = dl.holm_correction(
        macro["p_value"].to_numpy()
    )

    macro["significant_holm_005"] = (
        macro["p_value_holm"] < 0.05
    )

    return macro, pd.DataFrame(domain_rows)


def outcome_summary(data):

    rows = []

    for (domain, r), group in data.groupby(
        ["domain", "round"]
    ):

        gains = group["future_ndcg_gain"]

        rows.append({
            "domain": domain,
            "current_round": r,
            "future_round": r + 1,
            "n_queries": len(group),
            "mean_future_ndcg_gain": gains.mean(),
            "positive_gain_rate": (gains > 1e-12).mean(),
            "negative_gain_rate": (gains < -1e-12).mean(),
            "unchanged_rate": (
                gains.abs() <= 1e-12
            ).mean(),
            "mean_future_new_gold_at_5": (
                group["future_new_gold_at_5"].mean()
            ),
            "mean_future_new_gold_at_1000": (
                group["future_new_gold_at_1000"].mean()
            )
        })

    domains = pd.DataFrame(rows)

    metrics = [
        "mean_future_ndcg_gain",
        "positive_gain_rate",
        "negative_gain_rate",
        "unchanged_rate",
        "mean_future_new_gold_at_5",
        "mean_future_new_gold_at_1000"
    ]

    macro = domains.groupby(
        ["current_round", "future_round"],
        as_index=False
    )[metrics].mean()

    return domains, macro


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=BASE
    )

    parser.add_argument(
        "--performance-file",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--expansion-file",
        type=Path,
        required=True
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

    root = args.base_dir / EXPERIMENT

    performance_config = json.loads(
        (
            args.performance_file.parent
            / "config.json"
        ).read_text()
    )

    if (
        performance_config.get("ndcg_ranking_order")
        != "official_trec_eval"
    ):
        raise ValueError("Expected official trec_eval scores")

    if performance_config.get("domains") != DOMAINS:
        raise ValueError("Performance domain mismatch")

    rng = np.random.default_rng(args.random_seed)

    data = load_data(
        root,
        args.performance_file,
        args.expansion_file
    )

    print(f"Prediction observations: {len(data)}")

    print(
        data.groupby(["domain", "round"])
        .size().to_string()
    )

    macro, domains = correlation_analysis(
        data,
        rng,
        args.n_resamples
    )

    outcome_domains, outcome_macro = outcome_summary(data)

    if len(macro) != 84:
        raise ValueError("Expected 84 correlation records")

    if len(domains) != 588:
        raise ValueError("Expected 588 domain records")

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        root
        / "convergence_future_gains"
        / timestamp
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    data.to_csv(
        output_dir / "future_gain_per_query.csv",
        index=False
    )

    macro.to_csv(
        output_dir / "spearman_correlations.csv",
        index=False
    )

    domains.to_csv(
        output_dir / "spearman_correlations_per_domain.csv",
        index=False
    )

    outcome_domains.to_csv(
        output_dir / "future_outcomes_per_domain.csv",
        index=False
    )

    outcome_macro.to_csv(
        output_dir / "future_outcomes_macro.csv",
        index=False
    )

    config = {
        "dataset": "bright",
        "model": "Qwen3.6",
        "seed": 0,
        "domains": DOMAINS,
        "query_identity": QUERY_KEYS,
        "semantic_cutoff": 5,
        "current_rounds": [1, 2],
        "future_rounds": [2, 3],
        "features": FEATURES,
        "outcomes": OUTCOMES,
        "performance_file": str(args.performance_file),
        "expansion_file": str(args.expansion_file),
        "semantic_file": str(
            root / "semantic_similarity_rel1_k5"
            / "semantic_similarity_per_seed.csv"
        ),
        "redundancy_file": str(
            root
            / "document_redundancy_trajectory_context5_filter-enabled"
            / "redundancy_per_seed.csv"
        ),
        "reachability_file": str(
            root
            / "gold_reachability_rel1_k5-10-100-1000"
            / "gold_reachability_per_seed.csv"
        ),
        "n_resamples": args.n_resamples,
        "random_seed": args.random_seed,
        "correlation": "mean_within_domain_Spearman",
        "aggregation": "equal_valid_domain_weights",
        "bootstrap_unit": "query_within_domain",
        "bootstrap_method": "percentile",
        "bootstrap_validity": "all_included_domains_defined",
        "confidence_level": 0.95,
        "p_value_method": "two_sided_within_domain_permutation",
        "multiple_testing": "Holm",
        "testing_family": "all_valid_macro_correlations",
        "domain_correlations": "descriptive_only",
        "missing_values": "complete_pairs",
        "minimum_queries_per_domain": 5,
        "ndcg_evaluator": "official_trec_eval",
        "ndcg_per_query_precision": 4,
        "threshold_analysis": "omitted_to_avoid_duplication",
        "interpretation": "exploratory_one_step_associations",
        "implementation_reference": str(DL_SCRIPT),
        "timestamp": timestamp
    }

    (output_dir / "config.json").write_text(
        json.dumps(config, indent=2)
    )

    print("Analysis completed")

    print("Correlation records:", len(macro))

    print(
        "Valid correlations:",
        macro["spearman_rho"].notna().sum()
    )

    print(
        "Significant after Holm:",
        macro["significant_holm_005"].sum()
    )

    selected = macro.loc[
        macro["outcome"].eq("future_ndcg_gain")
        & macro["feature"].isin([
            "overlap",
            "cross_similarity",
            "cross_distinct_ids",
            "semantic_novelty",
            "lexical_novelty",
            "context_repetition_rate"
        ])
    ]

    columns = [
        "current_round",
        "feature",
        "n_queries_used",
        "n_valid_domains",
        "spearman_rho",
        "ci_lower",
        "ci_upper",
        "p_value_holm"
    ]

    print("Convergence versus future nDCG gain")

    print(
        selected[columns]
        .round(4)
        .to_string(index=False)
    )

    print("Future outcomes")

    print(
        outcome_macro.round(4).to_string(index=False)
    )

    print(f"Results saved to: {output_dir}")


if __name__ == "__main__":
    main()
