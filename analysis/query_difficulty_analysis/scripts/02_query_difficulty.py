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
GROUPS = ["Zero", "Low", "Medium", "High"]
ROUNDS = [f"ndcg_r{r}" for r in range(4)]

for dataset in args.datasets:
    path = BASE / dataset
    out = path / "results"
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(
        path / "data/per_query_scores.csv",
        dtype={"query_id": str}
    )

    positive = df.loc[df.ndcg_r0 > 0, "ndcg_r0"]
    q1, q2 = positive.quantile([1/3, 2/3])

    for method, (low, medium) in {
        "quantile": (q1, q2),
        "fixed": (0.25, 0.50)
    }.items():
        df[f"difficulty_{method}"] = np.select(
            [
                df.ndcg_r0 == 0,
                df.ndcg_r0 <= low,
                df.ndcg_r0 <= medium
            ],
            ["Zero", "Low", "Medium"],
            default="High"
        )

    for r in range(1, 4):
        df[f"gain_r{r}"] = (
            df[f"ndcg_r{r}"] - df[f"ndcg_r{r-1}"]
        )

    df["total_gain"] = df.ndcg_r3 - df.ndcg_r0
    df["late_gain"] = df.ndcg_r3 - df.ndcg_r1

    metrics = ROUNDS + [
        "gain_r1", "gain_r2", "gain_r3",
        "total_gain", "late_gain"
    ]

    df.to_csv(out / "per_query_difficulty.csv", index=False)

    pd.DataFrame([
        {"method": "quantile", "low": q1, "medium": q2},
        {"method": "fixed", "low": 0.25, "medium": 0.50}
    ]).to_csv(out / "difficulty_thresholds.csv", index=False)

    print(f"\n{dataset}")
    print("Quantile thresholds:", round(q1, 4), round(q2, 4))

    for method in ["quantile", "fixed"]:
        col = f"difficulty_{method}"

        counts = df.groupby(col).size().reindex(
            GROUPS, fill_value=0
        )

        pooled = df.groupby(col)[metrics].mean().reindex(GROUPS)

        domain = df.groupby(["domain", col])[metrics].mean()

        macro = domain.groupby(level=1).mean().reindex(GROUPS)

        pooled.insert(0, "n_queries", counts)
        macro.insert(0, "n_queries", counts)

        pooled.to_csv(out / f"difficulty_{method}_pooled.csv")
        macro.to_csv(out / f"difficulty_{method}_macro.csv")

        display = macro.copy()
        display[metrics] *= 100

        print(f"\n{method}")
        print(display.round(2).to_string())

        domain.insert(
            0, "n_queries",
            df.groupby(["domain", col]).size()
        )

        domain.to_csv(
            out / f"difficulty_{method}_per_domain.csv"
        )
