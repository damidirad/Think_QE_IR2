import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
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
folder = Path(__file__).resolve().parent
repo = folder.parents[2]
results = folder / "results" / dataset
figures = folder / "figures"
figures.mkdir(exist_ok=True)

expected_queries = {"dl19": 43, "dl20": 54}[dataset]
conditions = ["standard", "noaccum"]
labels = ["Standard ThinkQE", "No accumulation"]
colors = ["#3569A8", "#D97732"]

difficulty = repo / "query_difficulty_analysis"

effectiveness = {}
retrieval = {}
semantic = {}
lengths = {}

for condition in conditions:
    score_path = (
        difficulty / "api_standard" / dataset / "data/per_query_scores.csv"
        if condition == "standard"
        else folder / "data" / dataset / "per_query_scores.csv"
    )
    scores = pd.read_csv(
        score_path,
        dtype={"query_id": str}
    )

    effectiveness[condition] = scores.melt(
        id_vars="query_id",
        value_vars=[f"ndcg_r{r}" for r in range(4)],
        var_name="round",
        value_name="ndcg"
    )

    effectiveness[condition]["round"] = (
        effectiveness[condition]["round"].str[-1].astype(int)
    )

    retrieval[condition] = pd.read_csv(
        results / f"{condition}_Qwen3.6_s0_per_query.csv",
        dtype={"query_id": str}
    )

    experiment = (
        args.base
        / f"{dataset}_Qwen3.6_{condition}_k5_s0_r0-1-2-3"
    )

    semantic[condition] = pd.read_csv(
        experiment / "semantic_similarity_rel2"
        / "semantic_similarity_per_seed.csv",
        dtype={"query_id": str}
    )

    semantic[condition] = semantic[condition].query("seed == 0")

expansion_files = sorted(
    (args.base / "query_expansion_analysis").glob(
        "Qwen3.6_s0_*/query_expansion_per_round.csv"
    )
)

assert expansion_files, "No original expansion data found"

reference = None

for path in expansion_files:
    df = pd.read_csv(path, dtype={"query_id": str})

    df = df[
        (df["dataset"] == dataset)
        & (df["model"] == "Qwen3.6")
        & (df["seed"] == 0)
    ]

    df = df[
        ["query_id", "round", "bm25_query_words"]
    ].sort_values(["query_id", "round"]).reset_index(drop=True)

    assert len(df) == expected_queries * 3

    if reference is not None:
        pd.testing.assert_frame_equal(reference, df)

    reference = df

lengths["standard"] = reference
lengths["noaccum"] = retrieval["noaccum"]

print("Original query-length source:", expansion_files[-1])

effect_stats = pd.read_csv(results / "effectiveness_statistics.csv")
retrieval_stats = pd.read_csv(results / "retrieval_statistics.csv")
semantic_stats = pd.read_csv(results / "semantic_statistics.csv")

query_ids = set(effectiveness["standard"]["query_id"])

assert len(query_ids) == expected_queries

for source in [effectiveness, retrieval, semantic, lengths]:
    for condition, df in source.items():
        assert set(df["query_id"]) == query_ids
        assert not df.duplicated(["query_id", "round"]).any()

        required_rounds = (
            [1, 2, 3] if source is lengths else [0, 1, 2, 3]
        )

        for r in required_rounds:
            assert len(df[df["round"] == r]) == expected_queries


def bootstrap(values):
    values = np.asarray(values, dtype=float)
    assert np.isfinite(values).all()

    rng = np.random.default_rng(0)

    indices = rng.integers(
        0, len(values), size=(10000, len(values))
    )

    samples = values[indices].mean(axis=1)

    return (
        values.mean(),
        np.quantile(samples, 0.025),
        np.quantile(samples, 0.975)
    )


def plot_panel(ax, data, metric, rounds, ylabel, title,
               scale=1, stats=None):

    upper_bounds = {}

    for condition, label, color in zip(
        conditions, labels, colors
    ):
        means, lower, upper = [], [], []

        for r in rounds:
            values = (
                data[condition]
                .loc[data[condition]["round"] == r, metric]
                .to_numpy() * scale
            )

            mean, lo, hi = bootstrap(values)

            means.append(mean)
            lower.append(lo)
            upper.append(hi)

            upper_bounds[r] = max(
                upper_bounds.get(r, -np.inf), hi
            )

        ax.plot(
            rounds, means,
            marker="o",
            linewidth=1.8,
            markersize=4,
            color=color,
            label=label
        )

        ax.fill_between(
            rounds, lower, upper,
            color=color,
            alpha=0.12
        )

    if stats is not None:
        for _, row in stats.iterrows():
            r = int(row["round"])

            if r in rounds and row["p_holm"] < 0.05:
                ax.annotate(
                    "*",
                    (r, upper_bounds[r]),
                    xytext=(0, 5),
                    textcoords="offset points",
                    ha="center",
                    fontsize=13
                )

    ax.set_title(title, loc="left", fontsize=11)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Interaction round")
    ax.set_xticks(rounds)
    ax.set_xticklabels([f"R{r}" for r in rounds])
    ax.grid(axis="y", alpha=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.margins(y=0.18)


fig, axes = plt.subplots(2, 2, figsize=(9, 6.5))

plot_panel(
    axes[0, 0], effectiveness, "ndcg",
    [0, 1, 2, 3], "nDCG@10 (%)",
    "(a) Retrieval effectiveness",
    scale=100, stats=effect_stats
)

plot_panel(
    axes[0, 1], retrieval, "overlap_at_5",
    [1, 2, 3], "Overlap@5 (%)",
    "(b) Ranking convergence",
    scale=100,
    stats=retrieval_stats.query("metric == 'overlap_at_5'")
)

plot_panel(
    axes[1, 0], semantic, "cross_similarity",
    [1, 2, 3], "Mean cosine similarity",
    "(c) Semantic convergence",
    stats=semantic_stats.query("metric == 'cross_similarity'")
)

plot_panel(
    axes[1, 1], lengths, "bm25_query_words",
    [1, 2, 3], "Mean query words",
    "(d) Expanded query length"
)

handles, legend_labels = axes[0, 0].get_legend_handles_labels()

fig.legend(
    handles, legend_labels,
    loc="upper center",
    ncol=2,
    frameon=False,
    bbox_to_anchor=(0.5, 0.94)
)

fig.suptitle(
    f"{dataset.upper()} — Accumulation ablation",
    fontsize=14,
    fontweight="bold"
)

fig.text(
    0.5, 0.015,
    "Shaded areas: pointwise 95% bootstrap CIs. "
    "* Holm-adjusted p < 0.05 within metric family.",
    ha="center",
    fontsize=8
)

fig.tight_layout(rect=[0, 0.045, 1, 0.88])

output = figures / f"{dataset}_accumulation_ablation"

fig.savefig(output.with_suffix(".png"), dpi=300, bbox_inches="tight")
fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")

plt.close(fig)

print("Saved:", output.with_suffix(".png"))
print("Saved:", output.with_suffix(".pdf"))
