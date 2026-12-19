from pathlib import Path
import argparse
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
parser.add_argument("--resamples", type=int, default=10000)
args = parser.parse_args()

BASE = Path(args.base)
GROUPS = ["Zero", "Low", "Medium", "High"]
rng = np.random.default_rng(42)

METRICS = [
    "ndcg_r0", "ndcg_r1", "ndcg_r2", "ndcg_r3",
    "gain_r1", "gain_r2", "gain_r3",
    "total_gain", "late_gain"
]

def bootstrap(g, metrics):
    domain_means = []
    domain_boots = []
    counts = []

    for _, domain in g.groupby("domain"):
        values = domain[metrics].to_numpy(dtype=float)
        n = len(values)

        counts.append(n)
        domain_means.append(values.mean(axis=0))

        boot = np.empty((args.resamples, len(metrics)))

        for start in range(0, args.resamples, 500):
            end = min(start + 500, args.resamples)

            indices = rng.integers(
                0, n, size=(end-start, n)
            )

            boot[start:end] = values[indices].mean(axis=1)

        domain_boots.append(boot)

    means = np.asarray(domain_means)
    boots = np.asarray(domain_boots)

    results = []

    for aggregation in ["pooled", "macro"]:
        weights = counts if aggregation == "pooled" else None

        observed = np.average(
            means, axis=0, weights=weights
        )

        distribution = np.average(
            boots, axis=0, weights=weights
        )

        lower, upper = np.quantile(
            distribution, [0.025, 0.975], axis=0
        )

        for i, metric in enumerate(metrics):
            results.append({
                "aggregation": aggregation,
                "metric": metric,
                "mean": observed[i]*100,
                "ci_lower": lower[i]*100,
                "ci_upper": upper[i]*100,
                "n_queries": len(g),
                "n_domains": len(counts),
                "singleton_domains": sum(n == 1 for n in counts),
                "n_resamples": args.resamples
            })

    return results

all_difficulty = []
all_oracle = []

for dataset in args.datasets:
    path = BASE / dataset / "results"

    df = pd.read_csv(
        path / "per_query_oracle.csv",
        dtype={"query_id": str}
    )

    difficulty_results = []

    for method in ["quantile", "fixed"]:
        col = f"difficulty_{method}"

        for group in GROUPS:
            g = df[df[col] == group]

            if g.empty:
                continue

            for result in bootstrap(g, METRICS):
                difficulty_results.append({
                    "dataset": dataset,
                    "method": method,
                    "group": group,
                    **result
                })

    difficulty = pd.DataFrame(difficulty_results)

    difficulty.to_csv(
        path / "difficulty_bootstrap_ci.csv",
        index=False
    )

    all_difficulty.append(difficulty)

    oracle_metrics = [
        "oracle_ndcg_0_3",
        "oracle_ndcg_1_3",
        "oracle_gain_0_3",
        "oracle_gain_1_3"
    ]

    oracle = pd.DataFrame(bootstrap(df, oracle_metrics))
    oracle.insert(0, "dataset", dataset)

    oracle.to_csv(
        path / "oracle_bootstrap_ci.csv",
        index=False
    )

    all_oracle.append(oracle)

    print(f"\n{dataset}: difficulty gains")

    selected = difficulty[
        (difficulty.aggregation == "macro") &
        (difficulty.method == "quantile") &
        (difficulty.metric.isin([
            "gain_r1", "gain_r2", "gain_r3", "late_gain"
        ]))
    ]

    print(selected[[
        "group", "metric", "mean",
        "ci_lower", "ci_upper", "n_queries"
    ]].round(3).to_string(index=False))

    print(f"\n{dataset}: oracle confidence intervals")

    print(oracle[
        oracle.aggregation == "macro"
    ][[
        "metric", "mean", "ci_lower", "ci_upper"
    ]].round(3).to_string(index=False))

pd.concat(all_difficulty, ignore_index=True).to_csv(
    BASE / "difficulty_bootstrap_ci_all.csv",
    index=False
)

pd.concat(all_oracle, ignore_index=True).to_csv(
    BASE / "oracle_bootstrap_ci_all.csv",
    index=False
)
