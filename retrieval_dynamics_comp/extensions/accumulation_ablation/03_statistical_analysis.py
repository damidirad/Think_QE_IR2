import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from statsmodels.stats.multitest import multipletests


def paired_statistics(delta, n_resamples=10000, seed=0):
    rng = np.random.default_rng(seed)

    n = len(delta)
    observed = delta.mean()

    indices = rng.integers(
        0, n, size=(n_resamples, n)
    )

    bootstrap = delta[indices].mean(axis=1)

    signs = rng.choice(
        [-1, 1], size=(n_resamples, n)
    )

    null = (signs * delta).mean(axis=1)

    p = (
        1 + np.sum(np.abs(null) >= abs(observed) - 1e-12)
    ) / (n_resamples + 1)

    lower, upper = np.quantile(
        bootstrap, [0.025, 0.975]
    )

    return observed, lower, upper, p


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        choices=["dl19", "dl20"],
        required=True
    )

    args = parser.parse_args()

    root = Path(__file__).resolve().parents[3]
    base = root / "query_difficulty_analysis"

    standard = pd.read_csv(
        base / "api_standard" / args.dataset
        / "data/per_query_scores.csv",
        dtype={"query_id": str}
    )

    noaccum = pd.read_csv(
        Path(__file__).resolve().parent / "data" / args.dataset
        / "per_query_scores.csv",
        dtype={"query_id": str}
    )

    df = standard.merge(
        noaccum,
        on="query_id",
        suffixes=("_standard", "_noaccum"),
        validate="one_to_one"
    )

    expected = {"dl19": 43, "dl20": 54}[args.dataset]

    assert len(df) == len(standard) == len(noaccum) == expected

    assert np.allclose(
        df.ndcg_r0_standard,
        df.ndcg_r0_noaccum,
        atol=1e-8,
        rtol=0
    )

    rows = []

    for r in range(1, 4):
        x = f"ndcg_r{r}_standard"
        y = f"ndcg_r{r}_noaccum"

        if x not in df or y not in df:
            continue

        delta = (df[y] - df[x]).to_numpy() * 100

        assert np.isfinite(delta).all()

        mean, lower, upper, p = paired_statistics(delta)

        rows.append({
            "dataset": args.dataset,
            "round": r,
            "n_queries": len(delta),
            "standard_ndcg": df[x].mean() * 100,
            "noaccum_ndcg": df[y].mean() * 100,
            "delta_ndcg": mean,
            "ci_lower": lower,
            "ci_upper": upper,
            "p_raw": p,
            "improved": int((delta > 1e-6).sum()),
            "worsened": int((delta < -1e-6).sum()),
            "unchanged": int((abs(delta) <= 1e-6).sum())
        })

    result = pd.DataFrame(rows)

    assert not result.empty

    result["p_holm"] = multipletests(
        result.p_raw,
        method="holm"
    )[1]

    result["significant"] = result.p_holm < 0.05

    result["preliminary"] = set(result["round"]) != {1, 2, 3}

    out = Path(__file__).resolve().parent / "results" / args.dataset
    out.mkdir(parents=True, exist_ok=True)

    result.to_csv(
        out / "effectiveness_statistics.csv",
        index=False
    )

    print(result.round(4).to_string(index=False))
    print("Saved:", out)


if __name__ == "__main__":
    main()
