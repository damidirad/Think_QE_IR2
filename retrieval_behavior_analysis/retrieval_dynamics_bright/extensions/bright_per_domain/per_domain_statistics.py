from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright/"
    "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
)
OUT = Path(__file__).resolve().parent

N_RESAMPLES = 10000
SEED = 42
rng = np.random.default_rng(SEED)

semantic = pd.read_csv(
    BASE / "semantic_similarity_rel1_k5/"
    "semantic_similarity_per_query.csv"
)

lexical = pd.read_csv(
    BASE / "query_expansion_analysis/"
    "Qwen3.6_s0_20261208_183934_979387/"
    "query_expansion_per_round.csv"
)

gold = pd.read_csv(
    BASE / "gold_reachability_rel1_k5-10-100-1000/"
    "gold_reachability_per_query.csv"
)

metrics = pd.read_csv(
    BASE / "statistical_analysis/"
    "20261208_184829_475732/all_query_metrics.csv"
)

summary = pd.read_csv(
    OUT / "per_domain_summary.csv"
).set_index("domain")

keys = ["domain", "query_id", "round"]

# Validate experimental configuration
for source in [lexical, metrics]:
    assert set(source["dataset"]) == {"bright"}
    assert set(source["model"]) == {"Qwen3.6"}
    assert set(source["seed"]) == {0}

gold = gold.loc[gold["cutoff"] == 5]

sources = {
    "overlap": semantic,
    "lexical_novelty": lexical,
    "new_gold": gold,
    "ndcg_at_10": metrics
}

# Select R1 and R3 observations
frames = []

for metric, source in sources.items():
    frame = source.loc[
        source["round"].isin([1, 3]),
        keys + [metric]
    ].copy()

    assert len(frame) == 1498, metric
    assert not frame.duplicated(keys).any(), metric
    assert np.isfinite(frame[metric]).all(), metric

    frames.append(frame)

df = frames[0]

for frame in frames[1:]:
    df = df.merge(
        frame,
        on=keys,
        validate="one_to_one"
    )

assert len(df) == 1498
assert df["domain"].nunique() == 7

assert df.groupby(
    ["domain", "query_id"]
)["round"].nunique().eq(2).all()

assert len(df[["domain", "query_id"]].drop_duplicates()) == 749

# Convert proportions to percentage points
for metric in [
    "overlap", "lexical_novelty", "ndcg_at_10"
]:
    df[metric] *= 100

# Validate against existing descriptive results
for domain, group in df.groupby("domain"):
    assert group["query_id"].nunique() == summary.loc[
        domain, "n_queries"
    ]

    for metric in sources:
        for r in [1, 3]:
            observed = group.loc[
                group["round"] == r, metric
            ].mean()

            expected = summary.loc[
                domain, f"{metric}_r{r}"
            ]

            assert np.isclose(
                observed, expected, atol=1e-8
            ), (domain, metric, r, observed, expected)

print("Validation passed: 749 queries, 7 domains")


def paired_test(a, b):
    delta = b - a
    n = len(delta)
    observed = delta.mean()

    # Two-sided paired randomization test
    signs = rng.choice(
        [-1, 1], size=(N_RESAMPLES, n)
    )

    null_means = (signs * delta).mean(axis=1)

    p = (
        np.sum(
            np.abs(null_means) >= abs(observed) - 1e-12
        ) + 1
    ) / (N_RESAMPLES + 1)

    # Paired percentile bootstrap confidence interval
    indices = rng.integers(
        0, n, size=(N_RESAMPLES, n)
    )

    boot_means = delta[indices].mean(axis=1)
    ci_low, ci_high = np.percentile(
        boot_means, [2.5, 97.5]
    )

    sd = delta.std(ddof=1)
    dz = observed / sd if sd > 0 else np.nan

    return {
        "n_queries": n,
        "mean_r1": a.mean(),
        "mean_r3": b.mean(),
        "mean_difference": observed,
        "ci_lower": ci_low,
        "ci_upper": ci_high,
        "cohens_dz": dz,
        "n_increased": int((delta > 1e-12).sum()),
        "n_decreased": int((delta < -1e-12).sum()),
        "n_unchanged": int(
            (np.abs(delta) <= 1e-12).sum()
        ),
        "p_value": p
    }


def holm_correction(p_values):
    p_values = np.asarray(p_values)
    m = len(p_values)
    order = np.argsort(p_values)

    adjusted_sorted = np.maximum.accumulate(
        (m - np.arange(m)) * p_values[order]
    )

    adjusted = np.empty(m)
    adjusted[order] = np.minimum(adjusted_sorted, 1.0)

    return adjusted


results = []

for domain, group in df.groupby("domain"):
    for metric in sources:
        wide = group.pivot(
            index="query_id",
            columns="round",
            values=metric
        )

        assert wide.notna().all().all()

        result = paired_test(
            wide[1].to_numpy(),
            wide[3].to_numpy()
        )

        results.append({
            "domain": domain,
            "metric": metric,
            "round_a": 1,
            "round_b": 3,
            **result
        })

results = pd.DataFrame(results)

assert len(results) == 28

# One correction family covering all comparisons
results["p_value_holm"] = holm_correction(
    results["p_value"]
)

results["significant_holm_005"] = (
    results["p_value_holm"] < 0.05
)

results.to_csv(
    OUT / "per_domain_statistical_tests.csv",
    index=False
)

columns = [
    "domain",
    "metric",
    "mean_difference",
    "ci_lower",
    "ci_upper",
    "cohens_dz",
    "p_value",
    "p_value_holm",
    "significant_holm_005"
]

print(results[columns].round(5).to_string(index=False))

print("\nSignificant domains per metric:")

counts = results.groupby("metric")[
    "significant_holm_005"
].agg(["sum", "count"])

print(counts.to_string())

print("\nTotal significant tests:",
      results["significant_holm_005"].sum(), "/ 28")

print("\nSaved:", OUT / "per_domain_statistical_tests.csv")
