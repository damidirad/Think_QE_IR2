
import argparse
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests


parser = argparse.ArgumentParser()
parser.add_argument("--dataset", choices=["dl19", "dl20"], required=True)
parser.add_argument(
    "--base",
    type=Path,
    default=Path.home() / "thinkqe_backups/retrieval_analysis"
)
args = parser.parse_args()

script_dir = Path(__file__).resolve().parent

paired_statistics = runpy.run_path(
    str(script_dir / "03_statistical_analysis.py")
)["paired_statistics"]

metrics = [
    "within_similarity",
    "cross_similarity",
    "cross_distinct_ids",
    "gold_similarity",
    "semantic_novelty"
]

expected_queries = {"dl19": 43, "dl20": 54}[args.dataset]


def load_condition(condition):
    path = (
        args.base
        / f"{args.dataset}_Qwen3.6_{condition}_k5_s0_r0-1-2-3"
        / "semantic_similarity_rel2"
        / "semantic_similarity_per_seed.csv"
    )

    df = pd.read_csv(path, dtype={"query_id": str})
    df = df[df["seed"] == 0].copy()

    assert df["query_id"].nunique() == expected_queries
    assert len(df) == expected_queries * 4
    assert set(df["round"]) == {0, 1, 2, 3}
    assert not df.duplicated(["query_id", "round"]).any()

    return df


standard = load_condition("standard")
noaccum = load_condition("noaccum")

keys = ["query_id", "round"]

assert set(map(tuple, standard[keys].to_numpy())) == set(
    map(tuple, noaccum[keys].to_numpy())
)

merged = standard.merge(
    noaccum,
    on=keys,
    suffixes=("_standard", "_noaccum"),
    validate="one_to_one"
)

baseline = merged[merged["round"] == 0]

for metric in ["within_similarity", "gold_similarity"]:
    assert np.allclose(
        baseline[f"{metric}_standard"],
        baseline[f"{metric}_noaccum"],
        atol=1e-6,
        rtol=0
    ), f"Baseline mismatch: {metric}"

results = []

for round_id in [2, 3]:
    subset = merged[merged["round"] == round_id]

    for metric in metrics:
        a = subset[f"{metric}_standard"].to_numpy()
        b = subset[f"{metric}_noaccum"].to_numpy()

        valid_a = np.isfinite(a)
        valid_b = np.isfinite(b)
        valid = valid_a & valid_b

        delta = b[valid] - a[valid]

        if len(delta) >= 2:
            observed, lower, upper, p = paired_statistics(delta)
        else:
            observed = lower = upper = p = np.nan

        results.append({
            "dataset": args.dataset,
            "round": round_id,
            "metric": metric,
            "total_queries": expected_queries,
            "valid_standard": int(valid_a.sum()),
            "valid_noaccum": int(valid_b.sum()),
            "n_paired": int(valid.sum()),
            "standard": a[valid].mean() if valid.any() else np.nan,
            "noaccum": b[valid].mean() if valid.any() else np.nan,
            "delta": observed,
            "ci_lower": lower,
            "ci_upper": upper,
            "p_raw": p,
            "increased": int((delta > 1e-8).sum()),
            "decreased": int((delta < -1e-8).sum()),
            "unchanged": int((np.abs(delta) <= 1e-8).sum()),
            "exploratory": True
        })

result = pd.DataFrame(results)

p_values = result["p_raw"].fillna(1.0).to_numpy()

result["p_holm"] = multipletests(
    p_values,
    method="holm"
)[1]

result.loc[result["p_raw"].isna(), "p_holm"] = np.nan
result["significant"] = result["p_holm"] < 0.05

output = script_dir / "results" / args.dataset
output.mkdir(parents=True, exist_ok=True)

path = output / "semantic_statistics.csv"
result.to_csv(path, index=False)

print("Baseline validation passed")
print(result.round(4).to_string(index=False))
print("Saved to:", path)
