from pathlib import Path
import argparse
import pandas as pd
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
args = parser.parse_args()

BASE = Path(args.base)

for dataset in args.datasets:
    path = BASE / dataset
    out = path / "results"
    out.mkdir(parents=True, exist_ok=True)

    source = out / "per_query_difficulty.csv"

    if not source.exists():
        source = path / "data/per_query_scores.csv"

    df = pd.read_csv(source, dtype={"query_id": str})

    rounds = [f"ndcg_r{r}" for r in range(4)]
    scores = df[rounds].to_numpy()

    assert np.isfinite(scores).all()
    assert ((scores >= 0) & (scores <= 1)).all()
    assert not df.duplicated(["domain", "query_id"]).any()

    df["oracle_round_0_3"] = scores.argmax(axis=1)
    df["oracle_ndcg_0_3"] = scores.max(axis=1)

    df["oracle_round_1_3"] = scores[:, 1:].argmax(axis=1) + 1
    df["oracle_ndcg_1_3"] = scores[:, 1:].max(axis=1)

    for suffix in ["0_3", "1_3"]:
        df[f"oracle_gain_{suffix}"] = (
            df[f"oracle_ndcg_{suffix}"] - df.ndcg_r3
        )

    df.to_csv(out / "per_query_oracle.csv", index=False)

    def macro(values):
        return values.groupby(df.domain).mean().mean()

    policies = {
        f"Fixed R{r}": (
            pd.Series(r, index=df.index),
            df[f"ndcg_r{r}"]
        )
        for r in range(4)
    }

    for suffix in ["0_3", "1_3"]:
        policies[f"Oracle {suffix}"] = (
            df[f"oracle_round_{suffix}"],
            df[f"oracle_ndcg_{suffix}"]
        )

    summary = []

    for policy, (stops, ndcg) in policies.items():
        summary.append({
            "policy": policy,
            "pooled_ndcg": ndcg.mean() * 100,
            "macro_ndcg": macro(ndcg) * 100,
            "mean_rounds": stops.mean(),
            "round_savings_pct": (1 - stops.mean()/3)*100,
            "macro_gain_vs_r3": (
                macro(ndcg) - macro(df.ndcg_r3)
            ) * 100
        })

    summary = pd.DataFrame(summary)
    summary.to_csv(out / "oracle_summary.csv", index=False)

    distributions = []

    for suffix in ["0_3", "1_3"]:
        counts = df[f"oracle_round_{suffix}"].value_counts()
        counts = counts.reindex(range(4), fill_value=0)

        for r, count in counts.items():
            distributions.append({
                "oracle": suffix,
                "round": r,
                "n_queries": count,
                "percentage": count / len(df) * 100
            })

        for method in ["quantile", "fixed"]:
            col = f"difficulty_{method}"

            if col not in df.columns:
                continue

            counts = pd.crosstab(
                df[col], df[f"oracle_round_{suffix}"]
            ).reindex(
                index=["Zero", "Low", "Medium", "High"],
                columns=range(4),
                fill_value=0
            )

            percentages = counts.div(counts.sum(axis=1), axis=0)*100

            counts.to_csv(
                out / f"oracle_{suffix}_{method}_counts.csv"
            )

            percentages.to_csv(
                out / f"oracle_{suffix}_{method}_pct.csv"
            )

    distribution = pd.DataFrame(distributions)

    distribution.to_csv(
        out / "oracle_round_distribution.csv", index=False
    )

    print(f"\n{dataset}: {len(df)} queries")
    print(summary.round(3).to_string(index=False))
    print("\nOptimal stopping distribution:")
    print(distribution.round(2).to_string(index=False))
