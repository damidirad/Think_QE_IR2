from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path("/scratch-shared/scur0915/query_difficulty")
OUT = BASE / "api_standard"

DL = Path(
    "/scratch-shared/scur0915/retrieval_analysis/"
    "official_ndcg/20261209_145424_242294/"
    "all_query_metrics.csv"
)

BRIGHT = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright/"
    "bright_Qwen3.6_standard_k5_s0_r0-1-2-3/"
    "statistical_analysis/20261208_184829_475732/"
    "all_query_metrics.csv"
)

dl = pd.read_csv(DL, dtype={"query_id": str})
bright = pd.read_csv(BRIGHT, dtype={"query_id": str})

dl["domain"] = dl["dataset"]

df = pd.concat([dl, bright], ignore_index=True)

expected = {
    "dl19": 43,
    "dl20": 54,
    "bright": 749
}

assert len(df) == 3384
assert df["model"].eq("Qwen3.6").all()
assert df["seed"].eq(0).all()
assert df["ndcg_at_10"].between(0, 1).all()
assert not df.duplicated(
    ["dataset", "domain", "query_id", "round"]
).any()

for dataset, n_queries in expected.items():

    data = df[df["dataset"] == dataset].copy()

    assert len(data) == n_queries * 4

    rounds = data.groupby(
        ["domain", "query_id"]
    )["round"].apply(set)

    assert len(rounds) == n_queries
    assert rounds.apply(lambda x: x == {0, 1, 2, 3}).all()

    wide = data.pivot(
        index=["dataset", "domain", "query_id"],
        columns="round",
        values="ndcg_at_10"
    ).reset_index()

    wide.columns.name = None

    wide = wide.rename(columns={
        0: "ndcg_r0",
        1: "ndcg_r1",
        2: "ndcg_r2",
        3: "ndcg_r3"
    })

    path = OUT / dataset / "data"
    path.mkdir(parents=True, exist_ok=True)

    data.to_csv(path / "all_query_metrics.csv", index=False)
    wide.to_csv(path / "per_query_scores.csv", index=False)

    pooled = data.groupby("round")["ndcg_at_10"].mean()

    macro = (
        data.groupby(["domain", "round"])["ndcg_at_10"]
        .mean()
        .groupby("round")
        .mean()
    )

    print(f"\n{dataset}: {len(wide)} queries")
    print("Pooled nDCG:", (pooled * 100).round(2).tolist())
    print("Macro nDCG: ", (macro * 100).round(2).tolist())

    print("Queries per domain:")
    print(wide.groupby("domain").size().to_string())

    print("Saved:", path / "per_query_scores.csv")
