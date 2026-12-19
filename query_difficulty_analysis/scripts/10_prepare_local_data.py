from pathlib import Path
import pandas as pd
import numpy as np

base = Path("local_standard/bright/data")
keys = ["split", "query_id", "round"]

expected_counts = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}

files = [
    "query_jaccard.csv",
    "query_gains.csv",
    "query_novelty.csv",
]

frames = {}

for name in files:
    df = pd.read_csv(base / name, dtype={"query_id": str})

    assert len(df) == 2996
    assert not df.duplicated(keys).any()
    assert df["ndcg_at_10"].between(0, 100).all()

    rounds = df.groupby(["split", "query_id"])["round"].apply(set)
    assert len(rounds) == 749
    assert rounds.apply(lambda x: x == {0, 1, 2, 3}).all()

    counts = df.groupby("split")["query_id"].nunique().to_dict()
    assert counts == expected_counts

    frames[name] = df.set_index(keys).sort_index()

    print(name, "passed:", len(df), "rows")

reference = frames["query_jaccard.csv"]

for name in files[1:]:
    other = frames[name]

    assert reference.index.equals(other.index)

    diff = np.abs(
        reference["ndcg_at_10"] - other["ndcg_at_10"]
    ).max()

    print(name, "maximum nDCG difference:", diff)
    assert diff < 1e-8

df = reference.reset_index()

domain_means = df.pivot_table(
    index="split",
    columns="round",
    values="ndcg_at_10",
    aggfunc="mean",
)

baseline = pd.read_csv(
    base / "fixed_round_baseline.csv"
).set_index("split").sort_index()

baseline_cols = [
    f"round_{r}_ndcg_at_10" for r in range(4)
]

official = baseline[baseline_cols].copy()
official.columns = range(4)

assert domain_means.index.equals(official.index)
assert baseline["queries"].to_dict() == expected_counts

difference = (domain_means - official).abs()

print("\nRecomputed domain nDCG@10:")
print(domain_means.round(4))

print("\nMaximum baseline difference:")
print(difference.max())

assert difference.to_numpy().max() <= 0.011

print("\nMacro nDCG@10:")
print(domain_means.mean().round(6))

print("\nPooled nDCG@10:")
print(df.groupby("round")["ndcg_at_10"].mean().round(6))

df = df.rename(columns={"split": "domain"})
df["dataset"] = "bright"
df["model"] = "Qwen3.6-27B-FP8"
df["seed"] = 0
df["ndcg_at_10"] /= 100

long = df[
    ["dataset", "domain", "model", "seed",
     "query_id", "round", "ndcg_at_10"]
]

long.to_csv(base / "all_query_metrics.csv", index=False)

wide = long.pivot(
    index=["dataset", "domain", "query_id"],
    columns="round",
    values="ndcg_at_10",
).reset_index()

wide.columns = [
    "dataset", "domain", "query_id",
    "ndcg_r0", "ndcg_r1", "ndcg_r2", "ndcg_r3",
]

assert len(wide) == 749
assert not wide.isna().any().any()

wide.to_csv(base / "per_query_scores.csv", index=False)

print("\nSaved all_query_metrics.csv:", len(long), "rows")
print("Saved per_query_scores.csv:", len(wide), "rows")
print("All validation checks passed.")
