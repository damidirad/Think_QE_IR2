from pathlib import Path
import pandas as pd

BASE = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright/"
    "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
)

OUT = Path(__file__).resolve().parent

semantic = pd.read_csv(
    BASE / "semantic_similarity_rel1_k5/"
    "semantic_similarity_domain_summary.csv"
)

lexical = pd.read_csv(
    BASE / "query_expansion_analysis/"
    "Qwen3.6_s0_20261208_183934_979387/"
    "query_expansion_summary.csv"
)

gold = pd.read_csv(
    BASE / "gold_reachability_rel1_k5-10-100-1000/"
    "gold_reachability_summary.csv"
)

metrics = pd.read_csv(
    BASE / "statistical_analysis/"
    "20261208_184829_475732/all_query_metrics.csv"
)

assert len(metrics) == 2996
assert metrics["domain"].nunique() == 7
assert not metrics.duplicated(
    ["domain", "query_id", "round"]
).any()

assert set(metrics["round"]) == {0, 1, 2, 3}
assert metrics.groupby(
    ["domain", "query_id"]
)["round"].nunique().eq(4).all()

ndcg = (
    metrics.groupby(["domain", "round"])
    .agg(
        n_queries=("query_id", "nunique"),
        ndcg_at_10=("ndcg_at_10", "mean")
    )
    .reset_index()
)

semantic = semantic[
    [
        "domain", "round", "overlap",
        "cross_distinct_ids",
        "semantic_novelty",
        "new_documents"
    ]
]

lexical = lexical[
    [
        "domain", "round",
        "lexical_novelty",
        "bm25_query_words"
    ]
]

gold = gold.loc[
    gold["cutoff"] == 5,
    [
        "domain", "round",
        "new_gold", "cumulative_recall"
    ]
]

df = (
    ndcg.merge(
        semantic, on=["domain", "round"],
        validate="one_to_one"
    )
    .merge(
        gold, on=["domain", "round"],
        validate="one_to_one"
    )
    .merge(
        lexical, on=["domain", "round"],
        how="left", validate="one_to_one"
    )
)

assert len(df) == 28

for col in [
    "ndcg_at_10",
    "overlap",
    "lexical_novelty",
    "cumulative_recall"
]:
    df[col] *= 100

required = [
    "ndcg_at_10", "overlap",
    "lexical_novelty", "new_gold"
]

assert df.loc[
    df["round"] > 0, required
].notna().all().all()

df.to_csv(
    OUT / "per_domain_all_rounds.csv",
    index=False
)

wide = df.pivot(
    index="domain",
    columns="round"
)

summary = pd.DataFrame(index=wide.index)

summary["n_queries"] = wide["n_queries"][0]

for metric in [
    "overlap",
    "lexical_novelty",
    "new_gold",
    "ndcg_at_10"
]:
    for r in [1, 2, 3]:
        summary[f"{metric}_r{r}"] = wide[metric][r]

summary["ndcg_late_gain"] = (
    wide["ndcg_at_10"][3]
    - wide["ndcg_at_10"][1]
)

summary["ndcg_first_gain"] = (
    wide["ndcg_at_10"][1]
    - wide["ndcg_at_10"][0]
)

summary["ndcg_total_gain"] = (
    wide["ndcg_at_10"][3]
    - wide["ndcg_at_10"][0]
)

summary["best_mean_round"] = (
    wide["ndcg_at_10"][[1, 2, 3]].idxmax(axis=1)
)

summary.to_csv(
    OUT / "per_domain_summary.csv"
)

cols = [
    "n_queries",
    "overlap_r1",
    "overlap_r3",
    "lexical_novelty_r1",
    "lexical_novelty_r3",
    "new_gold_r1",
    "new_gold_r3",
    "ndcg_late_gain",
    "best_mean_round"
]

print(summary[cols].round(2).to_string())

print("\nDomain-macro averages:")
print(
    df.groupby("round")[
        [
            "ndcg_at_10",
            "overlap",
            "lexical_novelty",
            "new_gold"
        ]
    ].mean().round(4).to_string()
)

print("\nConsistency across domains:")

print(
    "Increasing overlap:",
    (summary["overlap_r3"] >
     summary["overlap_r1"]).sum(), "/ 7"
)

print(
    "Decreasing lexical novelty:",
    (summary["lexical_novelty_r3"] <
     summary["lexical_novelty_r1"]).sum(), "/ 7"
)

print(
    "Decreasing gold discovery:",
    (summary["new_gold_r3"] <
     summary["new_gold_r1"]).sum(), "/ 7"
)

print(
    "Best mean round before R3:",
    (summary["best_mean_round"] < 3).sum(), "/ 7"
)
