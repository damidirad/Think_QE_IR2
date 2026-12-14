from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
parser.add_argument("--datasets", nargs="+",
                    default=["dl19", "dl20", "bright"])
parser.add_argument("--permutations", type=int, default=10000)
args = parser.parse_args()

BASE = Path(args.base)
SOURCE = Path("/scratch-shared/scur0920/thinkqe/outputs")

DOMAINS = [
    "biology",
    "earth_science",
    "economics",
    "psychology",
    "robotics",
    "stackoverflow",
    "sustainable_living"
]

OUTCOMES = [
    "ndcg_r0",
    "gain_r1",
    "late_gain",
    "total_gain",
    "oracle_round_1_3"
]

rng = np.random.default_rng(42)

def holm(pvalues):
    p = np.asarray(pvalues, dtype=float)
    adjusted = np.full(len(p), np.nan)

    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]

    if len(order):
        adjusted[order] = np.minimum(
            np.maximum.accumulate(
                p[order] * np.arange(len(order), 0, -1)
            ), 1
        )

    return adjusted

def load_lengths(dataset):
    domains = DOMAINS if dataset == "bright" else [dataset]
    rows = []

    for domain in domains:
        path = (
            SOURCE /
            f"{domain}_Qwen3.6__batched_s0" /
            "bm25-aug0_result_retrieval.trec.topics.jsonl"
        )

        with path.open() as f:
            for line in f:
                if not line.strip():
                    continue

                qid, query = json.loads(line)

                rows.append({
                    "domain": domain,
                    "query_id": str(qid),
                    "query_length_words": len(query.split()),
                    "query_length_chars": len(query)
                })

    df = pd.DataFrame(rows)

    assert not df.duplicated(
        ["domain", "query_id"]
    ).any()

    return df

def within_domain_test(df, outcome):
    correlations = []
    null_distributions = []

    for domain, g in df.groupby("domain"):
        x = rankdata(g.query_length_words)
        y = rankdata(g[outcome])

        x = x - x.mean()
        y = y - y.mean()

        denominator = (
            np.linalg.norm(x) * np.linalg.norm(y)
        )

        if denominator == 0:
            continue

        rho = np.dot(x, y) / denominator
        correlations.append(rho)

        null = np.empty(args.permutations)

        for i in range(args.permutations):
            null[i] = (
                np.dot(x, rng.permutation(y)) /
                denominator
            )

        null_distributions.append(null)

    if not correlations:
        return np.nan, np.nan, 0

    observed = np.mean(correlations)
    null = np.mean(null_distributions, axis=0)

    p = (
        1 + np.sum(np.abs(null) >= abs(observed)-1e-12)
    ) / (args.permutations + 1)

    return observed, p, len(correlations)

all_results = []

for dataset in args.datasets:
    path = BASE / dataset / "results"

    df = pd.read_csv(
        path / "per_query_oracle.csv",
        dtype={"query_id": str}
    )

    lengths = load_lengths(dataset)

    merged = df.merge(
        lengths,
        on=["domain", "query_id"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    assert merged["_merge"].eq("both").all(), (
        merged["_merge"].value_counts()
    )

    df = merged.drop(columns="_merge")

    df.to_csv(
        path / "per_query_length_analysis.csv",
        index=False
    )

    results = []

    for outcome in OUTCOMES:
        rho, p = spearmanr(
            df.query_length_words,
            df[outcome]
        )

        results.append({
            "dataset": dataset,
            "aggregation": "pooled",
            "outcome": outcome,
            "rho": rho,
            "p_raw": p,
            "n_queries": len(df),
            "n_domains": df.domain.nunique()
        })

        if dataset == "bright":
            rho, p, n_domains = within_domain_test(
                df, outcome
            )

            results.append({
                "dataset": dataset,
                "aggregation": "within_domain_macro",
                "outcome": outcome,
                "rho": rho,
                "p_raw": p,
                "n_queries": len(df),
                "n_domains": n_domains
            })

    results = pd.DataFrame(results)
    results["p_holm"] = holm(results.p_raw)
    results["significant"] = results.p_holm < 0.05

    results.to_csv(
        path / "query_length_correlations.csv",
        index=False
    )

    summary = (
        df.groupby("domain")["query_length_words"]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .reset_index()
    )

    summary.to_csv(
        path / "query_length_summary.csv",
        index=False
    )

    all_results.append(results)

    print(f"\n{dataset}: query length distribution")
    print(summary.round(2).to_string(index=False))

    print(f"\n{dataset}: Spearman correlations")
    print(results.round(6).to_string(index=False))

pd.concat(all_results, ignore_index=True).to_csv(
    BASE / "query_length_correlations_all.csv",
    index=False
)
