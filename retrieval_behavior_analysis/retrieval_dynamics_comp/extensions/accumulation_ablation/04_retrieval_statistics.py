import argparse
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

root = Path(__file__).resolve().parent

paired_statistics = runpy.run_path(
    str(root / "03_statistical_analysis.py")
)["paired_statistics"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dataset", choices=["dl19", "dl20"], required=True
    )
    args = parser.parse_args()

    out = root / "results" / args.dataset

    standard = pd.read_csv(
        out / "standard_Qwen3.6_s0_per_query.csv"
    )
    noaccum = pd.read_csv(
        out / "noaccum_Qwen3.6_s0_per_query.csv"
    )

    metrics = [
        "overlap_at_5",
        "new_docs_at_5",
        "new_gold_at_5",
        "cumulative_recall_at_5"
    ]

    expected = {"dl19": 43, "dl20": 54}[args.dataset]
    keys = ["query_id", "seed", "round"]

    standard = standard[standard.seed == 0]
    noaccum = noaccum[noaccum.seed == 0]

    for df in [standard, noaccum]:
        assert not df.duplicated(keys).any()
        assert df.query_id.nunique() == expected
        assert set(df["round"]) == {0, 1, 2, 3}
        assert len(df) == expected * 4

    assert set(standard.query_id) == set(noaccum.query_id)

    paired = standard.merge(
        noaccum,
        on=keys,
        suffixes=("_standard", "_noaccum"),
        validate="one_to_one"
    )

    assert len(paired) == expected * 4

    baseline = paired[paired["round"] == 0]

    for metric in metrics[1:]:
        assert np.allclose(
            baseline[f"{metric}_standard"],
            baseline[f"{metric}_noaccum"]
        ), f"Baseline mismatch: {metric}"

    rows = []

    for t in [2, 3]:
        data = paired[paired["round"] == t]

        assert len(data) == expected

        for metric in metrics:
            x = data[f"{metric}_standard"].to_numpy()
            y = data[f"{metric}_noaccum"].to_numpy()

            scale = 100 if metric in [
                "overlap_at_5",
                "cumulative_recall_at_5"
            ] else 1

            x = x * scale
            y = y * scale
            delta = y - x

            assert np.isfinite(delta).all()

            observed, lower, upper, p = paired_statistics(delta)

            rows.append({
                "dataset": args.dataset,
                "round": t,
                "metric": metric,
                "n_queries": len(delta),
                "standard": x.mean(),
                "noaccum": y.mean(),
                "delta": observed,
                "ci_lower": lower,
                "ci_upper": upper,
                "p_raw": p,
                "increased": int((delta > 1e-10).sum()),
                "decreased": int((delta < -1e-10).sum()),
                "unchanged": int(
                    (np.abs(delta) <= 1e-10).sum()
                )
            })

    result = pd.DataFrame(rows)

    result["p_holm"] = multipletests(
        result["p_raw"], method="holm"
    )[1]

    result["significant"] = result["p_holm"] < 0.05
    result["exploratory"] = True

    path = out / "retrieval_statistics.csv"
    result.to_csv(path, index=False)

    print("Baseline validation passed")
    print("Number of tests:", len(result))
    print(result.round(4).to_string(index=False))
    print("Saved:", path)


if __name__ == "__main__":
    main()
