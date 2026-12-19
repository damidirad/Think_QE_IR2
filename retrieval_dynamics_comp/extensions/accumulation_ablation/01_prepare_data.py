import argparse
from pathlib import Path

import pandas as pd


parser = argparse.ArgumentParser()
parser.add_argument("--dataset", choices=["dl19", "dl20"], required=True)
parser.add_argument(
    "--base",
    type=Path,
    default=Path.home() / "thinkqe_backups/retrieval_analysis"
)
args = parser.parse_args()

dataset = args.dataset
expected_queries = {"dl19": 43, "dl20": 54}[dataset]

root = args.base / (
    f"{dataset}_Qwen3.6_standard_k5_s0_r0-1-2-3"
)

semantic = pd.read_csv(
    root / "semantic_similarity_rel2"
    / "semantic_similarity_per_seed.csv"
)

gold = pd.read_csv(
    root / "gold_reachability_rel2_k5-10-100-1000"
    / "gold_reachability_per_seed.csv"
)

semantic = semantic.loc[semantic["seed"] == 0].copy()

gold = gold.loc[
    (gold["seed"] == 0) & (gold["cutoff"] == 5)
].copy()

keys = ["query_id", "seed", "round"]

semantic = semantic[
    keys + ["overlap", "new_documents"]
].rename(columns={
    "overlap": "overlap_at_5",
    "new_documents": "new_docs_at_5"
})

gold = gold[
    keys + ["new_gold", "cumulative_recall"]
].rename(columns={
    "new_gold": "new_gold_at_5",
    "cumulative_recall": "cumulative_recall_at_5"
})

for name, frame in [("semantic", semantic), ("gold", gold)]:
    assert not frame.duplicated(keys).any(), name
    assert frame["query_id"].nunique() == expected_queries
    assert set(frame["round"]) == {0, 1, 2, 3}
    assert len(frame) == expected_queries * 4
    assert frame.groupby("query_id")["round"].nunique().eq(4).all()

assert set(map(tuple, semantic[keys].to_numpy())) == \
       set(map(tuple, gold[keys].to_numpy()))

data = semantic.merge(
    gold,
    on=keys,
    validate="one_to_one"
)

data["dataset"] = dataset
data["condition"] = "standard"
data["model"] = "Qwen3.6"

data = data.sort_values(["query_id", "round"])

output = Path(__file__).resolve().parent / "results" / dataset
output.mkdir(parents=True, exist_ok=True)

data.to_csv(
    output / "standard_Qwen3.6_s0_per_query.csv",
    index=False
)

metrics = [
    "overlap_at_5",
    "new_docs_at_5",
    "new_gold_at_5",
    "cumulative_recall_at_5"
]

summary = data.groupby("round")[metrics].mean()

summary.to_csv(
    output / "standard_Qwen3.6_s0_summary.csv"
)

print("Queries:", data["query_id"].nunique())
print("Observations:", len(data))
print(summary.to_string())
print("Saved:", output)
