from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

legend_handles = [
    Line2D([0], [0], marker="D", color="none",
           markerfacecolor="#333333",
           markeredgecolor="#333333",
           label="Mean"),
    Line2D([0], [0], marker="o", color="none",
           markerfacecolor="white",
           markeredgecolor="#333333",
           label="Median"),
    Line2D([0], [0], color="#333333",
           linewidth=4,
           label="Interquartile range")
]


base = Path(__file__).resolve().parent
output = base / "figures"
output.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    base / "input/query_gains.csv",
    dtype={"query_id": str}
)

domains = {
    "biology": ("Biology", 103),
    "earth_science": ("Earth Science", 116),
    "economics": ("Economics", 103),
    "psychology": ("Psychology", 101),
    "robotics": ("Robotics", 101),
    "stackoverflow": ("Stack Overflow", 117),
    "sustainable_living": ("Sustainable Living", 108)
}

rounds = [0, 1, 2, 3]

assert len(df) == 2996
assert not df.duplicated(["split", "query_id", "round"]).any()
assert df["ndcg_at_10"].between(0, 100).all()
assert set(df["split"]) == set(domains)
assert set(df["round"]) == set(rounds)

for split, (_, n) in domains.items():
    subset = df[df["split"] == split]
    assert subset["query_id"].nunique() == n
    assert subset.groupby("query_id")["round"].nunique().eq(4).all()

baseline = pd.read_csv(
    base / "input/fixed_round_baseline.csv"
).set_index("split")

means = df.groupby(["split", "round"])["ndcg_at_10"].mean().unstack()

for r in rounds:
    expected = baseline[f"round_{r}_ndcg_at_10"]
    diff = means[r].reindex(expected.index) - expected
    print(f"R{r} maximum baseline difference: {diff.abs().max():.6f}")

plt.rcParams.update({
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42
})

colors = ["#9CA3AF", "#4477AA", "#228833", "#AA3377"]

def plot_domain(ax, split):
    label, n = domains[split]

    values = [
        df.loc[
            (df["split"] == split) & (df["round"] == r),
            "ndcg_at_10"
        ].to_numpy()
        for r in rounds
    ]

    for r, scores in zip(rounds, values):
        if np.ptp(scores) > 0:
            parts = ax.violinplot(
                scores,
                positions=[r],
                widths=0.8,
                showmeans=False,
                showmedians=False,
                showextrema=False
            )

            for body in parts["bodies"]:
                body.set_facecolor(colors[r])
                body.set_edgecolor(colors[r])
                body.set_alpha(0.35)

        q1, median, q3 = np.percentile(scores, [25, 50, 75])

        ax.vlines(r, q1, q3, color="#333333", linewidth=4)

        ax.scatter(
            r, median,
            color="white",
            edgecolor="#333333",
            s=28,
            zorder=4
        )

        ax.scatter(
            r, scores.mean(),
            color="#333333",
            marker="D",
            s=24,
            zorder=5
        )

    ax.set_title(f"{label} (n={n})")
    ax.set_xticks(rounds, ["R0", "R1", "R2", "R3"])
    ax.set_xlim(-0.5, 3.5)
    ax.set_ylim(-2, 102)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", alpha=0.2)
    ax.set_xlabel("Retrieval round")
    ax.set_ylabel("nDCG@10")

fig, axes = plt.subplots(
    3, 3,
    figsize=(12, 10),
    sharey=True,
    constrained_layout=True
)

for ax, split in zip(axes.flat, domains):
    plot_domain(ax, split)

for ax in list(axes.flat)[len(domains):]:
    ax.set_visible(False)

fig.suptitle(
    "Per-query retrieval effectiveness across BRIGHT domains",
    fontsize=15
)

axes.flat[7].set_visible(True)
axes.flat[7].axis("off")
axes.flat[7].legend(
    handles=legend_handles,
    loc="center",
    frameon=False
)

fig.savefig(
    output / "bright_ndcg_distributions.png",
    dpi=300,
    bbox_inches="tight"
)

fig.savefig(
    output / "bright_ndcg_distributions.pdf",
    bbox_inches="tight"
)

plt.close(fig)

for split in domains:
    fig, ax = plt.subplots(figsize=(5, 4))
    plot_domain(ax, split)

    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=3,
        fontsize=8,
        frameon=False
    )

    fig.tight_layout()

    fig.savefig(
        output / f"{split}_ndcg_distribution.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

summary = (
    df.groupby(["split", "round"])["ndcg_at_10"]
    .agg(
        n="count",
        mean="mean",
        median="median",
        std=lambda x: x.std(ddof=0),
        q25=lambda x: x.quantile(0.25),
        q75=lambda x: x.quantile(0.75),
        zero_rate=lambda x: (x == 0).mean(),
        perfect_rate=lambda x: (x == 100).mean()
    )
    .reset_index()
)

summary.to_csv(
    base / "distribution_summary.csv",
    index=False
)

print("\nDistribution summary:")
print(summary.round(4).to_string(index=False))

print(f"\nFigures saved to {output}")
