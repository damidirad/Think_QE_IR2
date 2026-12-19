from pathlib import Path
import argparse
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
args = parser.parse_args()

BASE = Path(args.base)

def diagnostics(g):
    scores = g[[f"ndcg_r{r}" for r in range(4)]]

    initial_zero = scores.ndcg_r0.eq(0)
    all_zero = scores.eq(0).all(axis=1)
    recovered = initial_zero & scores.max(axis=1).gt(0)
    unchanged = scores.nunique(axis=1).eq(1)

    ties = (
        scores.eq(scores.max(axis=1), axis=0)
        .sum(axis=1).gt(1)
    )

    strict_r0 = scores.ndcg_r0.gt(
        scores.iloc[:, 1:].max(axis=1)
    )

    return {
        "n_queries": len(g),
        "initial_zero": initial_zero.sum(),
        "all_zero": all_zero.sum(),
        "recovered": recovered.sum(),
        "unchanged": unchanged.sum(),
        "ties": ties.sum(),
        "strict_r0": strict_r0.sum(),
        "initial_zero_pct": initial_zero.mean()*100,
        "persistent_zero_pct": all_zero.mean()*100,
        "recovery_pct": (
            recovered.sum()/initial_zero.sum()*100
            if initial_zero.any() else float("nan")
        ),
        "unchanged_pct": unchanged.mean()*100,
        "ties_pct": ties.mean()*100,
        "strict_r0_pct": strict_r0.mean()*100,
        "oracle_gain_0_3": (
            g.oracle_ndcg_0_3 - g.ndcg_r3
        ).mean()*100,
        "oracle_gain_1_3": (
            g.oracle_ndcg_1_3 - g.ndcg_r3
        ).mean()*100,
        "savings_0_3_pct": (
            1-g.oracle_round_0_3.mean()/3
        )*100,
        "savings_1_3_pct": (
            1-g.oracle_round_1_3.mean()/3
        )*100
    }

summary = []

for dataset in args.datasets:
    path = BASE / dataset / "results"

    df = pd.read_csv(
        path / "per_query_oracle.csv",
        dtype={"query_id": str}
    )

    overall = diagnostics(df)
    summary.append({"dataset": dataset, **overall})

    domains = pd.DataFrame([
        {"domain": domain, **diagnostics(g)}
        for domain, g in df.groupby("domain")
    ])

    domains.to_csv(
        path / "oracle_domain_diagnostics.csv",
        index=False
    )

    pd.DataFrame([overall]).to_csv(
        path / "oracle_diagnostics.csv",
        index=False
    )

    print(f"\n{dataset}")
    print(domains.round(2).to_string(index=False))

pd.DataFrame(summary).to_csv(
    BASE / "oracle_diagnostics_all_datasets.csv",
    index=False
)
