from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import kruskal

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
parser.add_argument("--permutations", type=int, default=20000)
args = parser.parse_args()

BASE = Path(args.base)
GROUPS = ["Zero", "Low", "Medium", "High"]
rng = np.random.default_rng(42)

def holm(pvalues):
    p = np.asarray(pvalues, dtype=float)
    adjusted = np.full(len(p), np.nan)

    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]

    if len(order):
        corrected = np.maximum.accumulate(
            p[order] * np.arange(len(order), 0, -1)
        )
        adjusted[order] = np.minimum(corrected, 1)

    return adjusted

def macro_weights(df):
    counts = df.groupby("domain")["domain"].transform("size")
    return 1 / (df.domain.nunique() * counts.to_numpy())

def paired_permutation(df, before, after):
    differences = (
        df[after] - df[before]
    ).to_numpy()

    weights = macro_weights(df)
    weighted = differences * weights
    observed = weighted.sum()

    if np.all(differences == 0):
        return observed, 1.0

    nonzero = weighted[weighted != 0]

    if len(nonzero) <= 16:
        n = len(nonzero)
        indices = np.arange(2**n, dtype=np.uint64)

        signs = 2 * (
            (indices[:, None] >>
             np.arange(n, dtype=np.uint64)) & 1
        ).astype(float) - 1

        null = signs @ nonzero
        p = np.mean(
            np.abs(null) >= abs(observed) - 1e-12
        )

    else:
        extreme = 0
        remaining = args.permutations

        while remaining > 0:
            batch = min(1000, remaining)

            signs = rng.choice(
                [-1, 1],
                size=(batch, len(nonzero))
            )

            null = signs @ nonzero

            extreme += np.sum(
                np.abs(null) >= abs(observed) - 1e-12
            )

            remaining -= batch

        p = (extreme + 1) / (args.permutations + 1)

    return observed, p

all_paired = []
all_groups = []

for dataset in args.datasets:
    path = BASE / dataset / "results"

    df = pd.read_csv(
        path / "per_query_difficulty.csv",
        dtype={"query_id": str}
    )

    paired_results = []
    group_results = []

    for method in ["quantile", "fixed"]:
        col = f"difficulty_{method}"

        for group in GROUPS:
            g = df[df[col] == group]

            for r in range(1, 4):
                before = f"ndcg_r{r-1}"
                after = f"ndcg_r{r}"

                if len(g) < 5:
                    effect = (
                        (g[after] - g[before])
                        .groupby(g.domain).mean().mean()
                    )
                    p = np.nan
                    status = "insufficient_sample"

                else:
                    effect, p = paired_permutation(
                        g, before, after
                    )
                    status = "tested"

                paired_results.append({
                    "dataset": dataset,
                    "method": method,
                    "group": group,
                    "comparison": f"R{r-1}-R{r}",
                    "n_queries": len(g),
                    "n_domains": g.domain.nunique(),
                    "mean_gain_points": effect * 100,
                    "p_raw": p,
                    "status": status
                })

        for outcome in ["total_gain", "late_gain"]:
            samples = [
                df.loc[df[col] == group, outcome].to_numpy()
                for group in GROUPS
                if (df[col] == group).sum() >= 5
            ]

            if len(samples) < 2:
                H, p = np.nan, np.nan

            elif np.unique(np.concatenate(samples)).size == 1:
                H, p = 0.0, 1.0

            else:
                H, p = kruskal(*samples)

            n = sum(len(s) for s in samples)
            k = len(samples)

            epsilon = (
                max(0, (H-k+1)/(n-k))
                if n > k and np.isfinite(H)
                else np.nan
            )

            group_results.append({
                "dataset": dataset,
                "method": method,
                "outcome": outcome,
                "n_queries": n,
                "n_groups": k,
                "H": H,
                "p_raw": p,
                "epsilon_squared": epsilon
            })

    paired = pd.DataFrame(paired_results)
    groups = pd.DataFrame(group_results)

    paired["p_holm"] = holm(paired.p_raw)
    groups["p_holm"] = holm(groups.p_raw)

    paired["significant"] = paired.p_holm < 0.05
    groups["significant"] = groups.p_holm < 0.05

    paired.to_csv(
        path / "difficulty_paired_tests.csv",
        index=False
    )

    groups.to_csv(
        path / "difficulty_group_tests.csv",
        index=False
    )

    all_paired.append(paired)
    all_groups.append(groups)

    print(f"\n{dataset}: paired tests")

    print(paired[[
        "method", "group", "comparison",
        "n_queries", "mean_gain_points",
        "p_raw", "p_holm", "status"
    ]].round(5).to_string(index=False))

    print(f"\n{dataset}: between-group tests")
    print(groups.round(5).to_string(index=False))

pd.concat(all_paired, ignore_index=True).to_csv(
    BASE / "difficulty_paired_tests_all.csv",
    index=False
)

pd.concat(all_groups, ignore_index=True).to_csv(
    BASE / "difficulty_group_tests_all.csv",
    index=False
)
