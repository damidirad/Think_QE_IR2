import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

DLBASE = Path("/scratch-shared/scur0915/retrieval_analysis")

BRBASE = Path(
    "/scratch-shared/scur0915/retrieval_analysis_bright"
    "/bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
)

DATASETS = ["dl19", "dl20", "bright"]

LABELS = {
    "dl19": "DL19",
    "dl20": "DL20",
    "bright": "BRIGHT"
}

COLORS = {
    "dl19": "#0072B2",
    "dl20": "#D55E00",
    "bright": "#009E73"
}

MARKERS = {
    "dl19": "o",
    "dl20": "s",
    "bright": "^"
}

OFFSETS = {
    "dl19": -0.035,
    "dl20": 0.0,
    "bright": 0.035
}

EXPECTED_QUERIES = {
    "dl19": 43,
    "dl20": 54,
    "bright": 749
}

PANELS = [
    {
        "id": "a",
        "metric": "overlap",
        "analysis": "semantic_similarity",
        "cutoff": 5,
        "rounds": [1, 2, 3],
        "datasets": DATASETS,
        "title": "Retrieval overlap",
        "ylabel": "Top-5 overlap",
        "ylim": (0, 1.05)
    },
    {
        "id": "b",
        "metric": "lexical_novelty",
        "analysis": "query_expansion",
        "cutoff": None,
        "rounds": [1, 2, 3],
        "datasets": DATASETS,
        "title": "Lexical novelty",
        "ylabel": "Novelty ratio",
        "ylim": (0, 1.05)
    },
    {
        "id": "c",
        "metric": "new_gold",
        "analysis": "gold_reachability",
        "cutoff": 1000,
        "rounds": [1, 2, 3],
        "datasets": DATASETS,
        "title": "Relevant-document discovery",
        "ylabel": "New gold documents@1000",
        "ylim": None
    },
    {
        "id": "d",
        "metric": "context_repetition_rate",
        "analysis": "document_redundancy",
        "cutoff": 5,
        "rounds": [2, 3],
        "datasets": DATASETS,
        "title": "Feedback repetition",
        "ylabel": "Repetition ratio",
        "ylim": (0, 1.05)
    },
    {
        "id": "e",
        "metric": "cross_distinct_ids",
        "analysis": "semantic_similarity",
        "cutoff": 5,
        "rounds": [1, 2, 3],
        "datasets": ["dl19", "dl20"],
        "title": "Semantic convergence: DL",
        "ylabel": "Mean cosine similarity",
        "ylim": (0.45, 0.75)
    },
    {
        "id": "f",
        "metric": "cross_distinct_ids",
        "analysis": "semantic_similarity",
        "cutoff": 5,
        "rounds": [1, 2, 3],
        "datasets": ["bright"],
        "title": "Semantic convergence: BRIGHT",
        "ylabel": "Mean cosine similarity",
        "ylim": (0.75, 0.90)
    },
    {
        "id": "g",
        "metric": "ndcg_at_10",
        "analysis": "retrieval_performance",
        "cutoff": 10,
        "rounds": [0, 1, 2, 3],
        "datasets": DATASETS,
        "title": "Retrieval effectiveness",
        "ylabel": "nDCG@10",
        "ylim": (0, 0.85)
    }
]


def configure_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 600
    })


def load_data(dl_path, bright_path):
    dl = pd.read_csv(dl_path)
    bright = pd.read_csv(bright_path)

    dl = dl[
        dl["dataset"].isin(["dl19", "dl20"])
        & dl["model"].eq("Qwen3.6")
    ].copy()

    dl["aggregation"] = "query_mean"

    bright = bright[
        bright["dataset"].eq("bright")
        & bright["model"].eq("Qwen3.6")
        & bright["aggregation"].eq("macro")
    ].copy()

    assert not dl.empty
    assert not bright.empty

    dl["source_file"] = str(dl_path.resolve())
    bright["source_file"] = str(bright_path.resolve())

    data = pd.concat([dl, bright], ignore_index=True)

    assert set(data["dataset"]) == set(DATASETS)
    assert data["condition"].eq("standard").all()
    assert data["n_seeds"].eq(1).all()
    assert data["seed_ids"].astype(str).eq("0").all()
    assert np.allclose(data["confidence_level"], 0.95)

    return data


def select_panel(data, panel):
    mask = (
        data["metric"].eq(panel["metric"])
        & data["analysis"].eq(panel["analysis"])
        & data["dataset"].isin(panel["datasets"])
        & data["round"].isin(panel["rounds"])
    )

    if panel["cutoff"] is None:
        mask &= data["cutoff"].isna()
    else:
        mask &= data["cutoff"].eq(panel["cutoff"])

    selected = data.loc[mask].copy()

    expected = len(panel["datasets"]) * len(panel["rounds"])

    assert len(selected) == expected, (
        f"{panel['id']}: expected {expected} rows, "
        f"found {len(selected)}"
    )

    assert not selected.duplicated(
        ["dataset", "round"]
    ).any()

    for dataset in panel["datasets"]:
        subset = selected[selected["dataset"].eq(dataset)]

        assert set(subset["round"]) == set(panel["rounds"])

        assert subset["n_valid_queries"].eq(
            EXPECTED_QUERIES[dataset]
        ).all()

        if dataset == "bright":
            assert subset["n_valid_domains"].eq(7).all()

    values = selected[
        ["mean", "ci_lower", "ci_upper"]
    ].to_numpy(dtype=float)

    assert np.isfinite(values).all()
    assert (selected["ci_lower"] <= selected["mean"]).all()
    assert (selected["ci_upper"] >= selected["mean"]).all()

    selected["panel"] = panel["id"]

    return selected


def plot_panel(ax, selected, panel):
    for dataset in panel["datasets"]:
        subset = selected[
            selected["dataset"].eq(dataset)
        ].sort_values("round")

        x = subset["round"].to_numpy(dtype=float)
        y = subset["mean"].to_numpy(dtype=float)

        lower = subset["ci_lower"].to_numpy(dtype=float)
        upper = subset["ci_upper"].to_numpy(dtype=float)

        errors = np.vstack([
            y - lower,
            upper - y
        ])

        ax.errorbar(
            x + OFFSETS[dataset],
            y,
            yerr=errors,
            color=COLORS[dataset],
            marker=MARKERS[dataset],
            markersize=5,
            linewidth=1.6,
            elinewidth=1.0,
            capsize=3,
            label=LABELS[dataset]
        )

    ax.set_title(
        f"({panel['id']}) {panel['title']}",
        loc="left",
        fontweight="semibold"
    )

    ax.set_xlabel("Interaction round")
    ax.set_ylabel(panel["ylabel"])

    ax.set_xticks(
        panel["rounds"],
        [f"R{r}" for r in panel["rounds"]]
    )

    ax.set_xlim(
        min(panel["rounds"]) - 0.2,
        max(panel["rounds"]) + 0.2
    )

    if panel["ylim"] is not None:
        ax.set_ylim(*panel["ylim"])
    else:
        ax.set_ylim(bottom=0)

    ax.grid(
        axis="y",
        alpha=0.25,
        linewidth=0.6
    )

    ax.set_axisbelow(True)


def save_figure(fig, output_dir, name):
    for extension in ["pdf", "png"]:
        path = output_dir / f"{name}.{extension}"

        fig.savefig(
            path,
            bbox_inches="tight",
            pad_inches=0.08,
            dpi=600
        )

        assert path.stat().st_size > 0

        print(f"Saved: {path}")

    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dl-stats",
        type=Path,
        default=(
            DLBASE
            / "statistical_analysis"
            / "20261209_145819_902051"
            / "confidence_intervals.csv"
        )
    )

    parser.add_argument(
        "--bright-stats",
        type=Path,
        default=(
            BRBASE
            / "statistical_analysis"
            / "20261208_184829_475732"
            / "confidence_intervals.csv"
        )
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DLBASE / "publication_figures_final"
    )

    args = parser.parse_args()

    configure_style()

    data = load_data(
        args.dl_stats,
        args.bright_stats
    )

    selected_panels = [
        select_panel(data, panel)
        for panel in PANELS
    ]

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    fig = plt.figure(figsize=(10, 12))

    gs = fig.add_gridspec(
        4, 2,
        height_ratios=[1, 1, 1, 1],
        hspace=0.65,
        wspace=0.35
    )

    axes = [
        fig.add_subplot(gs[0, 0]),
        fig.add_subplot(gs[0, 1]),
        fig.add_subplot(gs[1, 0]),
        fig.add_subplot(gs[1, 1]),
        fig.add_subplot(gs[2, 0]),
        fig.add_subplot(gs[2, 1]),
        fig.add_subplot(gs[3, :])
    ]

    for ax, selected, panel in zip(
        axes, selected_panels, PANELS
    ):
        plot_panel(ax, selected, panel)

    handles = [
        Line2D(
            [0], [0],
            color=COLORS[dataset],
            marker=MARKERS[dataset],
            linewidth=1.6,
            label=LABELS[dataset]
        )
        for dataset in DATASETS
    ]

    fig.legend(
        handles=handles,
        loc="upper center",
        ncol=3,
        frameon=False,
        bbox_to_anchor=(0.5, 0.98)
    )

    fig.subplots_adjust(
        top=0.93,
        bottom=0.06
    )

    save_figure(
        fig,
        args.output_dir,
        "retrieval_dynamics_combined"
    )

    individual_dir = args.output_dir / "individual"
    individual_dir.mkdir(exist_ok=True)

    for selected, panel in zip(
        selected_panels, PANELS
    ):
        fig, ax = plt.subplots(figsize=(5, 3.5))

        plot_panel(ax, selected, panel)

        ax.legend(frameon=False)

        save_figure(
            fig,
            individual_dir,
            f"{panel['id']}_{panel['metric']}"
        )

    plotted = pd.concat(
        selected_panels,
        ignore_index=True
    )

    plotted.to_csv(
        args.output_dir / "retrieval_dynamics_combined.csv",
        index=False
    )

    config = {
        "model": "Qwen3.6",
        "seed": 0,
        "condition": "standard",
        "confidence_level": 0.95,
        "confidence_intervals": "pointwise_bootstrap",
        "dl_aggregation": "query_mean",
        "bright_aggregation": "equal_domain_macro",
        "dl_relevance_threshold": 2,
        "bright_relevance_threshold": 1,
        "ndcg_evaluator": "official_trec_eval",
        "ndcg_gain": "linear",
        "dl_stats": str(args.dl_stats.resolve()),
        "bright_stats": str(args.bright_stats.resolve()),
        "semantic_similarity": (
            "Separate axes because embedding models differ"
        ),
        "panels": PANELS,
        "plotted_rows": len(plotted)
    }

    with (
        args.output_dir / "config.json"
    ).open("w") as f:
        json.dump(config, f, indent=2)

    print(f"Validated plotted rows: {len(plotted)}")
    print(f"Results saved to: {args.output_dir}")


if __name__ == "__main__":
    main()
