from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="api_standard")
args = parser.parse_args()

BASE = Path(args.base)
OUT = BASE / "figures"
OUT.mkdir(parents=True, exist_ok=True)

DATASETS = ["dl19", "dl20", "bright"]
GROUPS = ["Zero", "Low", "Medium", "High"]

COLORS = {
    "Zero": "#0072B2",
    "Low": "#D55E00",
    "Medium": "#009E73",
    "High": "#CC79A7"
}

MARKERS = {
    "Zero": "o",
    "Low": "s",
    "Medium": "^",
    "High": "D"
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 10,
    "legend.fontsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42
})

def save(fig, name):
    fig.savefig(
        OUT / f"{name}.pdf",
        bbox_inches="tight"
    )

    fig.savefig(
        OUT / f"{name}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)
    print(f"Saved {name}")

ci = pd.read_csv(
    BASE / "difficulty_bootstrap_ci_all.csv"
)

lookup = pd.read_csv(
    BASE / "lookup_oracle_summary_all.csv"
)

length = pd.read_csv(
    BASE / "query_length_correlations_all.csv"
)

# Difficulty trajectories

for method in ["quantile", "fixed"]:

    fig, axes = plt.subplots(
        1, 3, figsize=(7.1, 2.6),
        sharey=True
    )

    for ax, dataset in zip(axes, DATASETS):

        for group in GROUPS:
            g = ci[
                (ci.dataset == dataset) &
                (ci.method == method) &
                (ci.group == group) &
                (ci.aggregation == "macro") &
                (ci.metric.isin([
                    f"ndcg_r{r}" for r in range(4)
                ]))
            ].sort_values("metric")

            if g.empty:
                continue

            x = np.arange(4)
            y = g["mean"].to_numpy()
            lower = g.ci_lower.to_numpy()
            upper = g.ci_upper.to_numpy()

            n = int(g.n_queries.iloc[0])

            ax.plot(
                x, y,
                color=COLORS[group],
                marker=MARKERS[group],
                markersize=4,
                linewidth=1.5,
                linestyle="--" if n < 5 else "-",
                label=group
            )

            if n >= 5:
                ax.fill_between(
                    x, lower, upper,
                    color=COLORS[group],
                    alpha=0.13
                )

        ax.set_title(dataset.upper())
        ax.set_xticks(range(4))
        ax.set_xticklabels(["R0", "R1", "R2", "R3"])
        ax.set_xlabel("Expansion round")
        ax.set_ylim(0, 100)
        ax.grid(axis="y", alpha=0.2)

    axes[0].set_ylabel("nDCG@10")

    handles, labels = axes[0].get_legend_handles_labels()

    fig.legend(
        handles, labels,
        loc="upper center",
        ncol=4,
        frameon=False
    )

    fig.tight_layout(rect=[0, 0, 1, 0.88])

    save(fig, f"difficulty_trajectories_{method}")

# Late gains by difficulty

for method in ["quantile", "fixed"]:

    fig, axes = plt.subplots(
        1, 3, figsize=(7.1, 2.5),
        sharey=True
    )

    for ax, dataset in zip(axes, DATASETS):

        for i, group in enumerate(GROUPS):
            g = ci[
                (ci.dataset == dataset) &
                (ci.method == method) &
                (ci.group == group) &
                (ci.aggregation == "macro") &
                (ci.metric == "late_gain")
            ]

            if g.empty:
                continue

            row = g.iloc[0]

            if row.n_queries >= 5:
                ax.hlines(
                    i, row.ci_lower, row.ci_upper,
                    color=COLORS[group],
                    linewidth=1.5
                )

            ax.scatter(
                row["mean"], i,
                color=COLORS[group],
                marker=MARKERS[group],
                facecolors=(
                    "none" if row.n_queries < 5
                    else COLORS[group]
                ),
                s=30,
                zorder=3
            )

        ax.axvline(
            0, color="gray",
            linestyle="--", linewidth=0.8
        )

        ax.set_title(dataset.upper())
        ax.set_yticks(range(4))
        ax.set_yticklabels(GROUPS)
        ax.set_xlabel("R3 - R1")
        ax.grid(axis="x", alpha=0.2)

    axes[0].invert_yaxis()

    fig.tight_layout()

    save(fig, f"late_gains_{method}")

# Effectiveness-efficiency trade-off

fig, axes = plt.subplots(
    1, 3, figsize=(7.1, 2.7)
)

policies = {
    "Fixed R1": ("Fixed", "o", "#777777"),
    "Fixed R2": ("Fixed", "o", "#777777"),
    "Fixed R3": ("Fixed", "o", "#777777"),
    "lookup_quantile_1_3": (
        "Quantile lookup", "s", "#009E73"
    ),
    "lookup_fixed_1_3": (
        "Fixed lookup", "^", "#D55E00"
    ),
    "Oracle R1-R3": (
        "Oracle R1-R3", "D", "#0072B2"
    ),
    "Oracle R0-R3": (
        "Oracle R0-R3", "*", "#CC79A7"
    )
}

for ax, dataset in zip(axes, DATASETS):

    d = lookup[lookup.dataset == dataset]

    for policy, (label, marker, color) in policies.items():
        g = d[d.policy == policy]

        if g.empty:
            continue

        row = g.iloc[0]

        ax.scatter(
            row.round_savings_pct,
            row.macro_gain_vs_r3,
            marker=marker,
            color=color,
            s=45,
            label=label,
            alpha=0.9
        )

    ax.axhline(
        0, color="gray",
        linestyle="--", linewidth=0.8
    )

    ax.set_title(dataset.upper())
    ax.set_xlabel("Rounds saved (%)")
    ax.set_xlim(-5, 75)
    ax.grid(alpha=0.15)

axes[0].set_ylabel("nDCG@10 gain vs. R3")

handles, labels = axes[0].get_legend_handles_labels()
unique = dict(zip(labels, handles))

fig.legend(
    unique.values(), unique.keys(),
    loc="upper center",
    ncol=3,
    frameon=False
)

fig.tight_layout(rect=[0, 0, 1, 0.78])

save(fig, "oracle_tradeoff")

# Query length correlations

outcomes = [
    "ndcg_r0",
    "gain_r1",
    "late_gain",
    "total_gain",
    "oracle_round_1_3"
]

labels = [
    "Initial nDCG",
    "First-round gain",
    "Late gain",
    "Total gain",
    "Oracle round"
]

fig, ax = plt.subplots(figsize=(3.4, 2.8))

for aggregation, color, marker, offset in [
    ("pooled", "#0072B2", "o", -0.10),
    ("within_domain_macro", "#D55E00", "s", 0.10)
]:
    g = length[
        (length.dataset == "bright") &
        (length.aggregation == aggregation)
    ].set_index("outcome").reindex(outcomes)

    ax.scatter(
        g.rho,
        np.arange(len(outcomes)) + offset,
        color=color,
        marker=marker,
        label=(
            "Pooled" if aggregation == "pooled"
            else "Within-domain"
        ),
        s=30
    )

ax.axvline(
    0, color="gray",
    linestyle="--", linewidth=0.8
)

ax.set_yticks(range(len(labels)))
ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlim(-0.2, 0.2)
ax.set_xlabel("Spearman correlation")
ax.legend(frameon=False, loc="upper right")
ax.grid(axis="x", alpha=0.2)

fig.tight_layout()

save(fig, "query_length_correlations")
