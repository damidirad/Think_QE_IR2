import argparse
import importlib.util
import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from matplotlib.lines import Line2D

script = Path(__file__).resolve().with_name(
    "11_publication_figure.py"
)

spec = importlib.util.spec_from_file_location(
    "publication_figure", script
)

publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)

DATASETS = publication.DATASETS
COLORS = publication.COLORS
MARKERS = publication.MARKERS
LABELS = publication.LABELS

DLBASE = publication.DLBASE
BRBASE = publication.BRBASE

plotted_rows = []


def panel(metric, analysis, cutoff, title, ylabel,
          rounds, datasets=None, ylim=None):

    return {
        "id": "",
        "metric": metric,
        "analysis": analysis,
        "cutoff": cutoff,
        "title": title,
        "ylabel": ylabel,
        "rounds": rounds,
        "datasets": datasets or DATASETS,
        "ylim": ylim
    }


def create_figure(data, panels, shape, name, output_dir):

    nrows, ncols = shape

    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=(5 * ncols, 3.6 * nrows),
        squeeze=False
    )

    for i, (ax, definition) in enumerate(
        zip(axes.ravel(), panels)
    ):
        definition = definition.copy()
        definition["id"] = chr(97 + i)

        if definition["metric"] == "semantic_novelty":

            selected = data.loc[
                data["dataset"].isin(definition["datasets"])
                & data["analysis"].eq("semantic_similarity")
                & data["metric"].eq("semantic_novelty")
                & data["cutoff"].eq(5)
                & data["round"].isin(definition["rounds"])
            ].copy()

            expected = (
                len(definition["datasets"])
                * len(definition["rounds"])
            )

            assert len(selected) == expected
            assert not selected.duplicated(
                ["dataset", "round"]
            ).any()

            assert selected["n_valid_queries"].gt(0).all()

            assert np.isfinite(
                selected[["mean", "ci_lower", "ci_upper"]]
            ).all().all()

            assert (
                selected["ci_lower"] <= selected["mean"]
            ).all()

            assert (
                selected["mean"] <= selected["ci_upper"]
            ).all()

        else:

            selected = publication.select_panel(
                data, definition
            )

        selected["figure"] = name
        plotted_rows.append(selected)

        publication.plot_panel(
            ax, selected, definition
        )

    for ax in axes.ravel()[len(panels):]:
        ax.set_visible(False)

    handles = [
        Line2D(
            [0], [0],
            color=COLORS[d],
            marker=MARKERS[d],
            label=LABELS[d]
        )
        for d in DATASETS
    ]

    fig.legend(
        handles=handles,
        loc="upper center",
        ncol=3,
        frameon=False
    )

    fig.tight_layout(
        rect=[0, 0, 1, 0.94]
    )

    publication.save_figure(
        fig, output_dir, name
    )


def semantic_figures(data, output_dir):

    panels = []

    for metric, title, rounds in [
        ("within_similarity", "Within-round similarity", [0, 1, 2, 3]),
        ("cross_similarity", "Cross-round similarity", [1, 2, 3]),
        ("cross_distinct_ids", "Distinct-ID similarity", [1, 2, 3])
    ]:
        for datasets, label in [
            (["dl19", "dl20"], "DL"),
            (["bright"], "BRIGHT")
        ]:
            panels.append(
                panel(
                    metric,
                    "semantic_similarity",
                    5,
                    f"{title}: {label}",
                    "Mean cosine similarity",
                    rounds,
                    datasets
                )
            )

    create_figure(
        data, panels, (3, 2),
        "01_semantic_similarity",
        output_dir
    )


def convergence_figures(data, output_dir):

    panels = [
        panel(
            "overlap",
            "semantic_similarity",
            5,
            "Top-5 document overlap",
            "Overlap ratio",
            [1, 2, 3],
            ylim=(0, 1.05)
        ),
        panel(
            "new_documents",
            "semantic_similarity",
            5,
            "New documents relative to previous round",
            "Mean new documents",
            [1, 2, 3],
            ylim=(0, 5.2)
        )
    ]

    for datasets, label in [
        (["dl19", "dl20"], "DL"),
        (["bright"], "BRIGHT")
    ]:
        panels.append(
            panel(
                "semantic_novelty",
                "semantic_similarity",
                5,
                f"Conditional semantic novelty: {label}",
                "Mean semantic novelty",
                [1, 2, 3],
                datasets
            )
        )

    create_figure(
        data, panels, (2, 2),
        "02_retrieval_convergence",
        output_dir
    )


def reachability_figures(data, output_dir):

    panels = []

    for cutoff in [5, 10, 100, 1000]:
        for metric, label in [
            ("recall", "Current recall"),
            ("cumulative_recall", "Cumulative recall")
        ]:
            panels.append(
                panel(
                    metric,
                    "gold_reachability",
                    cutoff,
                    f"{label}@{cutoff}",
                    "Recall",
                    [0, 1, 2, 3],
                    ylim=(0, 1.05)
                )
            )

    create_figure(
        data, panels, (4, 2),
        "03_gold_reachability",
        output_dir
    )


def discovery_figures(data, output_dir):

    panels = [
        panel(
            "new_gold",
            "gold_reachability",
            cutoff,
            f"New gold documents@{cutoff}",
            "Mean new gold documents",
            [1, 2, 3]
        )
        for cutoff in [5, 10, 100, 1000]
    ]

    create_figure(
        data, panels, (2, 2),
        "04_gold_document_discovery",
        output_dir
    )


def redundancy_figures(data, output_dir):

    definitions = [
        (
            "context_repetition_rate",
            "Historical feedback repetition",
            "Repetition ratio",
            [2, 3],
            (0, 1.05)
        ),
        (
            "rejection_rate",
            "Candidate rejection",
            "Rejection ratio",
            [1, 2, 3],
            (0, 1.05)
        ),
        (
            "inspected_candidates",
            "Filtering inspection depth",
            "Mean candidates inspected",
            [1, 2, 3],
            None
        ),
        (
            "new_context_passages",
            "New feedback passage slots",
            "Mean new passage slots",
            [1, 2, 3],
            (0, 5.2)
        ),
        (
            "blacklist_size",
            "Persistent blacklist",
            "Mean blacklist size",
            [1, 2, 3],
            None
        ),
        (
            "within_context_duplicate_rate",
            "Within-context duplicate texts: BRIGHT",
            "Duplicate ratio",
            [1, 2, 3],
            (0, 1.05)
        )
    ]

    panels = [
        panel(
            metric,
            "document_redundancy",
            5,
            title,
            ylabel,
            rounds,
            datasets=["bright"] if metric == (
                "within_context_duplicate_rate"
            ) else None,
            ylim=ylim
        )
        for metric, title, ylabel, rounds, ylim
        in definitions
    ]

    create_figure(
        data, panels, (3, 2),
        "05_context_redundancy",
        output_dir
    )


def expansion_figures(data, output_dir):

    definitions = [
        ("lexical_novelty", "Lexical novelty", "Novelty ratio"),
        ("new_expansion_terms", "New expansion terms", "Mean unique terms"),
        ("repeated_expansion_terms", "Repeated expansion terms", "Mean unique terms"),
        ("bm25_query_words", "Accumulated BM25 query length", "Mean word count"),
        ("bm25_unique_terms", "Accumulated vocabulary", "Mean unique terms"),
        ("bm25_previous_round_jaccard", "BM25 query convergence", "Jaccard similarity")
    ]

    panels = [
        panel(
            metric,
            "query_expansion",
            None,
            title,
            ylabel,
            [1, 2, 3],
            ylim=(0, 1.05) if metric in [
                "lexical_novelty",
                "bm25_previous_round_jaccard"
            ] else None
        )
        for metric, title, ylabel in definitions
    ]

    create_figure(
        data, panels, (3, 2),
        "06_query_expansion",
        output_dir
    )


def performance_figures(data, output_dir):

    panels = [
        panel(
            f"ndcg_at_{cutoff}",
            "retrieval_performance",
            cutoff,
            f"Official nDCG@{cutoff}",
            f"nDCG@{cutoff}",
            [0, 1, 2, 3],
            ylim=(0, 1.05)
        )
        for cutoff in [5, 10]
    ]

    create_figure(
        data, panels, (1, 2),
        "07_retrieval_performance",
        output_dir
    )


def correlation_figures(correlations, output_dir):

    features = [
        "within_similarity",
        "cross_similarity",
        "cross_distinct_ids",
        "overlap",
        "semantic_novelty",
        "new_documents",
        "inspected_candidates",
        "rejection_rate",
        "context_repetition_rate",
        "new_context_passages",
        "lexical_novelty",
        "new_expansion_terms",
        "bm25_query_words",
        "bm25_previous_round_jaccard"
    ]

    outcomes = {
        "future_ndcg_gain": "Future nDCG gain",
        "future_new_gold_at_5": "Future new gold@5",
        "future_new_gold_at_1000": "Future new gold@1000"
    }

    assert not correlations.duplicated([
        "dataset",
        "current_round",
        "feature",
        "outcome"
    ]).any()

    for outcome, title in outcomes.items():

        fig, axes = plt.subplots(
            1, 2,
            figsize=(12, 8),
            sharey=True,
            sharex=True
        )

        for ax, current_round in zip(axes, [1, 2]):

            for i, dataset in enumerate(DATASETS):

                subset = correlations[
                    correlations["dataset"].eq(dataset)
                    & correlations["current_round"].eq(current_round)
                    & correlations["outcome"].eq(outcome)
                ].set_index("feature")

                for j, feature in enumerate(features):

                    if feature not in subset.index:
                        continue

                    row = subset.loc[feature]

                    rho = row["spearman_rho"]
                    lower = row["ci_lower"]
                    upper = row["ci_upper"]

                    if not np.isfinite(rho):
                        continue

                    y = j + (i - 1) * 0.22

                    if np.isfinite([lower, upper]).all():
                        ax.hlines(
                            y, lower, upper,
                            color=COLORS[dataset],
                            linewidth=1.2
                        )

                    ax.scatter(
                        rho, y,
                        color=COLORS[dataset],
                        marker=MARKERS[dataset],
                        s=24,
                        zorder=3
                    )

            ax.axvline(
                0,
                color="black",
                linestyle="--",
                linewidth=0.8
            )

            ax.set_xlim(-1, 1)

            ax.set_xlabel("Spearman correlation")

            ax.set_title(
                f"R{current_round} to R{current_round + 1}"
            )

            ax.grid(axis="x", alpha=0.2)

        axes[0].set_yticks(
            range(len(features)),
            [f.replace("_", " ") for f in features]
        )

        axes[0].invert_yaxis()

        handles = [
            Line2D(
                [0], [0],
                color=COLORS[d],
                marker=MARKERS[d],
                label=LABELS[d]
            )
            for d in DATASETS
        ]

        fig.suptitle(title, y=0.99)

        fig.legend(
            handles=handles,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.95),
            ncol=3,
            frameon=False
        )

        fig.tight_layout(
            rect=[0, 0, 1, 0.90]
        )

        publication.save_figure(
            fig,
            output_dir,
            f"08_{outcome}"
        )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dl-statistics-dir",
        type=Path,
        default=DLBASE / "statistical_analysis"
        / "20261209_145819_902051"
    )

    parser.add_argument(
        "--bright-statistics-dir",
        type=Path,
        default=BRBASE / "statistical_analysis"
        / "20261208_184829_475732"
    )

    parser.add_argument(
        "--dl-convergence-dir",
        type=Path,
        default=DLBASE / "convergence_future_gains"
        / "20261209_145838_213060"
    )

    parser.add_argument(
        "--bright-convergence-dir",
        type=Path,
        default=BRBASE / "convergence_future_gains"
        / "20261209_143716_384821"
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DLBASE / "supplementary_figures_final"
    )

    args = parser.parse_args()

    publication.configure_style()

    data = publication.load_data(
        args.dl_statistics_dir / "confidence_intervals.csv",
        args.bright_statistics_dir / "confidence_intervals.csv"
    )

    data = data.copy()

    mask = (
        data["dataset"].eq("bright")
        & data["analysis"].eq("document_redundancy")
        & data["metric"].eq("blacklist_size_text")
    )

    assert mask.any()

    data.loc[mask, "metric"] = "blacklist_size"

    dl_corr = pd.read_csv(
        args.dl_convergence_dir / "spearman_correlations.csv"
    )

    br_corr = pd.read_csv(
        args.bright_convergence_dir / "spearman_correlations.csv"
    )

    dl_corr["aggregation"] = "query_level"

    br_corr = br_corr[
        br_corr["aggregation"].eq("macro_within_domain")
    ].copy()

    correlations = pd.concat(
        [dl_corr, br_corr],
        ignore_index=True
    )

    assert correlations["model"].eq("Qwen3.6").all()
    assert correlations["seed"].eq(0).all()
    assert set(correlations["dataset"]) == set(DATASETS)

    valid = correlations["p_value_holm"].notna()

    assert valid.sum() == 196
    assert not (
        correlations.loc[valid, "p_value_holm"] < 0.05
    ).any()

    output_dir = args.output_dir / datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    figures_dir = output_dir / "figures"
    tables_dir = output_dir / "tables"

    figures_dir.mkdir(parents=True, exist_ok=False)
    tables_dir.mkdir(parents=True, exist_ok=False)

    semantic_figures(data, figures_dir)
    convergence_figures(data, figures_dir)
    reachability_figures(data, figures_dir)
    discovery_figures(data, figures_dir)
    redundancy_figures(data, figures_dir)
    expansion_figures(data, figures_dir)
    performance_figures(data, figures_dir)
    correlation_figures(correlations, figures_dir)

    pd.concat(
        plotted_rows,
        ignore_index=True
    ).to_csv(
        tables_dir / "plotted_confidence_intervals.csv",
        index=False
    )

    correlations.to_csv(
        tables_dir / "future_gain_correlations.csv",
        index=False
    )

    tests = []

    for path in [
        args.dl_statistics_dir,
        args.bright_statistics_dir
    ]:
        frame = pd.read_csv(
            path / "paired_statistical_tests.csv"
        )

        if "aggregation" in frame.columns:
            frame = frame[
                frame["aggregation"].eq("macro")
            ].copy()
        else:
            frame["aggregation"] = "query_mean"

        tests.append(frame)

    pd.concat(
        tests,
        ignore_index=True
    ).to_csv(
        tables_dir / "paired_statistical_tests.csv",
        index=False
    )

    config = {
        "model": "Qwen3.6",
        "seed": 0,
        "confidence_level": 0.95,
        "dl_statistics": str(args.dl_statistics_dir.resolve()),
        "bright_statistics": str(args.bright_statistics_dir.resolve()),
        "dl_convergence": str(args.dl_convergence_dir.resolve()),
        "bright_convergence": str(args.bright_convergence_dir.resolve()),
        "dl_aggregation": "query_mean",
        "bright_aggregation": "equal_domain_macro",
        "bright_correlation": "macro_within_domain",
        "ndcg_evaluator": "official_trec_eval",
        "ndcg_gain": "linear",
        "semantic_novelty": "conditional_on_new_documents",
        "blacklist_metric_alias": {
            "bright": "blacklist_size_text",
            "dl": "blacklist_size"
        },
        "duplicate_rate_datasets": ["bright"],
        "valid_correlations": int(valid.sum()),
        "significant_correlations_after_holm": 0,
        "confidence_intervals": "pointwise_bootstrap"
    }

    with (output_dir / "config.json").open("w") as f:
        json.dump(config, f, indent=2)

    print("PDF figures:", len(list(figures_dir.glob("*.pdf"))))
    print("PNG figures:", len(list(figures_dir.glob("*.png"))))
    print("CSV tables:", len(list(tables_dir.glob("*.csv"))))
    print("Results saved to:", output_dir)


if __name__ == "__main__":
    main()
