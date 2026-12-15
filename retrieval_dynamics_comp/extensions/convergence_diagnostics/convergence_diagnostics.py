from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import kruskal

OUT = Path(__file__).resolve().parent

TREC = Path(
    "/scratch-shared/scur0915/retrieval_analysis/"
    "convergence_future_gains/20261209_161444_184876/"
    "future_gain_per_query.csv"
)

BRIGHT = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright/"
    "bright_Qwen3.6_standard_k5_s0_r0-1-2-3/"
    "convergence_future_gains/20261209_143716_384821/"
    "future_gain_per_query.csv"
)

trec = pd.read_csv(TREC, dtype={"query_id": str})
bright = pd.read_csv(BRIGHT, dtype={"query_id": str})

trec["domain"] = trec["dataset"]

df = pd.concat([trec, bright], ignore_index=True)

assert len(df) == 1692
assert not df.duplicated(
    ["dataset", "domain", "query_id", "round"]
).any()

assert set(df["model"]) == {"Qwen3.6"}
assert set(df["seed"]) == {0}
assert (df["future_round"] == df["round"] + 1).all()

assert np.allclose(
    df["future_ndcg"] - df["ndcg_at_10"],
    df["future_ndcg_gain"],
    atol=1e-6
)

df["gain"] = df["future_ndcg_gain"] * 100

group_rows = []
test_rows = []
coverage_rows = []
composition_rows = []

features = [
    "overlap",
    "lexical_novelty",
    "semantic_novelty"
]

def holm(p):
    p = np.asarray(p)
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(
        1,
        np.maximum.accumulate(
            p[order] * (len(p) - np.arange(len(p)))
        )
    )
    return adjusted

def analyze(data, dataset, r, feature, total):

    coverage_rows.append({
        "dataset": dataset,
        "round": r,
        "feature": feature,
        "total": total,
        "valid": len(data),
        "excluded": total - len(data)
    })

    samples = []

    for label, group in data.groupby("group", observed=True):

        gains = group["gain"].to_numpy()

        group_rows.append({
            "dataset": dataset,
            "round": r,
            "feature": feature,
            "group": str(label),
            "n": len(group),
            "mean_gain": gains.mean(),
            "median_gain": np.median(gains),
            "domain_macro_gain": (
                group.groupby("domain")["gain"].mean().mean()
            )
        })

        for domain, part in group.groupby("domain"):
            composition_rows.append({
                "dataset": dataset,
                "round": r,
                "feature": feature,
                "group": str(label),
                "domain": domain,
                "n": len(part),
                "mean_gain": part["gain"].mean()
            })

        if len(gains) >= 5:
            samples.append(gains)

    k = len(samples)
    n = sum(len(s) for s in samples)

    if k < 2:
        return

    if np.ptp(np.concatenate(samples)) == 0:
        return

    h, p = kruskal(*samples)

    epsilon2 = max(0, (h - k + 1) / (n - k))

    test_rows.append({
        "dataset": dataset,
        "round": r,
        "feature": feature,
        "n": n,
        "groups": k,
        "H": h,
        "p_raw": p,
        "epsilon_squared": epsilon2
    })

for (dataset, r), part in df.groupby(
    ["dataset", "round"]
):

    for feature in features:

        data = part.dropna(
            subset=[feature, "gain"]
        ).copy()

        data["group"] = pd.qcut(
            data[feature],
            q=3,
            duplicates="drop"
        )

        analyze(
            data, dataset, r, feature, len(part)
        )

    data = part.dropna(
        subset=["overlap", "lexical_novelty", "gain"]
    ).copy()

    overlap_median = data["overlap"].median()
    lexical_median = data["lexical_novelty"].median()

    high_overlap = data["overlap"] >= overlap_median
    low_lexical = data["lexical_novelty"] <= lexical_median

    data["group"] = np.select(
        [
            high_overlap & low_lexical,
            high_overlap & ~low_lexical,
            ~high_overlap & low_lexical
        ],
        [
            "high_overlap_low_lexical",
            "high_overlap_high_lexical",
            "low_overlap_low_lexical"
        ],
        default="low_overlap_high_lexical"
    )

    analyze(
        data, dataset, r,
        "combined_overlap_lexical",
        len(part)
    )

groups = pd.DataFrame(group_rows)
tests = pd.DataFrame(test_rows)
coverage = pd.DataFrame(coverage_rows)
composition = pd.DataFrame(composition_rows)

tests["p_holm"] = (
    tests.groupby("dataset")["p_raw"]
    .transform(holm)
)

groups.to_csv(
    OUT / "convergence_group_summary.csv",
    index=False
)

tests.to_csv(
    OUT / "convergence_statistical_tests.csv",
    index=False
)

coverage.to_csv(
    OUT / "convergence_feature_coverage.csv",
    index=False
)

composition.to_csv(
    OUT / "convergence_domain_composition.csv",
    index=False
)

print("Feature coverage:")
print(coverage.to_string(index=False))

print("\nStatistical tests:")
print(tests.round(5).to_string(index=False))

print("\nSignificant tests after Holm correction:")
print(
    tests.loc[tests["p_holm"] < 0.05]
    .round(5).to_string(index=False)
)

print("\nGroup-level effectiveness gains:")
print(groups.round(4).to_string(index=False))
