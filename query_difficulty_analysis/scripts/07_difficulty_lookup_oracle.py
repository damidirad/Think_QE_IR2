from pathlib import Path
import argparse
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
args = parser.parse_args()

BASE = Path(args.base)
GROUPS = ["Zero", "Low", "Medium", "High"]

all_results = []

for dataset in args.datasets:
    path = BASE / dataset / "results"

    df = pd.read_csv(
        path / "per_query_oracle.csv",
        dtype={"query_id": str}
    )

    scores = df[
        [f"ndcg_r{r}" for r in range(4)]
    ].to_numpy()

    counts = df.groupby("domain")["domain"].transform("size")
    weights = 1 / (
        df.domain.nunique() * counts.to_numpy()
    )

    assert np.isclose(weights.sum(), 1)

    baseline = np.dot(weights, scores[:, 3])

    results = []
    mappings = []

    def evaluate(policy, stops):
        stops = np.asarray(stops, dtype=int)
        ndcg = scores[np.arange(len(df)), stops]

        macro = np.dot(weights, ndcg)

        results.append({
            "dataset": dataset,
            "policy": policy,
            "pooled_ndcg": ndcg.mean()*100,
            "macro_ndcg": macro*100,
            "mean_rounds": stops.mean(),
            "round_savings_pct": (
                1-stops.mean()/3
            )*100,
            "macro_gain_vs_r3": (
                macro-baseline
            )*100
        })

    for r in range(4):
        evaluate(
            f"Fixed R{r}",
            np.full(len(df), r)
        )

    for method in ["quantile", "fixed"]:
        col = f"difficulty_{method}"

        for min_round in [0, 1]:
            stops = np.full(len(df), -1)

            for group in GROUPS:
                mask = df[col].eq(group).to_numpy()

                if not mask.any():
                    continue

                group_scores = scores[mask, min_round:]
                group_weights = weights[mask]

                means = np.average(
                    group_scores,
                    axis=0,
                    weights=group_weights
                )

                best_round = int(
                    means.argmax() + min_round
                )

                stops[mask] = best_round

                mappings.append({
                    "dataset": dataset,
                    "method": method,
                    "min_round": min_round,
                    "group": group,
                    "n_queries": mask.sum(),
                    "best_round": best_round,
                    "weighted_ndcg": means.max()*100
                })

            assert (stops >= min_round).all()

            name = f"lookup_{method}_{min_round}_3"

            df[f"{name}_round"] = stops
            df[f"{name}_ndcg"] = scores[
                np.arange(len(df)), stops
            ]

            evaluate(name, stops)

    evaluate(
        "Oracle R0-R3",
        df.oracle_round_0_3
    )

    evaluate(
        "Oracle R1-R3",
        df.oracle_round_1_3
    )

    summary = pd.DataFrame(results)
    mapping = pd.DataFrame(mappings)

    summary.to_csv(
        path / "lookup_oracle_summary.csv",
        index=False
    )

    mapping.to_csv(
        path / "lookup_oracle_mapping.csv",
        index=False
    )

    df.to_csv(
        path / "per_query_lookup_oracle.csv",
        index=False
    )

    all_results.append(summary)

    print(f"\n{dataset}: lookup mappings")
    print(mapping.round(3).to_string(index=False))

    print(f"\n{dataset}: policy comparison")
    print(summary.round(3).to_string(index=False))

pd.concat(all_results, ignore_index=True).to_csv(
    BASE / "lookup_oracle_summary_all.csv",
    index=False
)
