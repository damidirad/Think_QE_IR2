
# Evaluates gold-document discovery, retention, loss, and recovery
# across ThinkQE retrieval rounds at configurable retrieval cutoffs.

import argparse
import json
from pathlib import Path


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Analyse gold-document reachability across ThinkQE retrieval rounds."
    )

    parser.add_argument(
        "--experiment-dir",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("/scratch-shared/scur0915/retrieval_analysis")
    )

    parser.add_argument(
        "--cutoffs",
        nargs="+",
        type=int,
        default=[5, 10, 100, 1000]
    )

    parser.add_argument(
        "--relevance-threshold",
        type=int,
        choices=[1, 2, 3],
        default=2
    )

    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir

    OUT = (
        args.experiment_dir
        if args.experiment_dir.is_absolute()
        else BASE / args.experiment_dir
    )

    CONFIG_PATH = OUT / "config.json"

    CUTOFFS = sorted(args.cutoffs)
    RELEVANCE_THRESHOLD = args.relevance_threshold

    CUTOFF_TAG = "-".join(map(str, CUTOFFS))

    SAVE = OUT / (
        f"gold_reachability_rel{RELEVANCE_THRESHOLD}"
        f"_k{CUTOFF_TAG}"
    )

    EXPECTED_QUERIES = {
        "dl19": 43,
        "dl20": 54
    }

    EXPECTED_JUDGMENTS = {
        "dl19": 9260,
        "dl20": 11386
    }

    # Validate arguments
    if min(CUTOFFS) <= 0:
        parser.error("--cutoffs must be positive")

    if len(CUTOFFS) != len(set(CUTOFFS)):
        parser.error("--cutoffs must contain unique values")

    if not OUT.is_dir():
        raise FileNotFoundError(
            f"Experiment directory not found: {OUT}"
        )

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError(
            f"Configuration not found: {CONFIG_PATH}"
        )

    if SAVE.exists() and not SAVE.is_dir():
        raise NotADirectoryError(SAVE)

    if SAVE.exists() and any(SAVE.iterdir()) and not args.overwrite:

        raise FileExistsError(
            f"Output directory already contains files: {SAVE}\n"
            "Use --overwrite to regenerate reachability results."
        )

    # Load experiment configuration
    with CONFIG_PATH.open(encoding="utf-8") as f:
        config = json.load(f)

    DATASET = config["dataset"]
    MODEL = config["model"]
    CONDITION = config["condition"]
    ABLATION = config.get("ablation")

    SEEDS = sorted(config["seeds"])
    ROUNDS = sorted(config["rounds"])

    RUNS = Path(config["runs_dir"])
    QRELS_PATH = Path(config["qrels_path"])

    ABLATION_TAG = f"{ABLATION}_" if ABLATION else ""

    MAX_CUTOFF = max(CUTOFFS)

    # Validate experiment configuration
    if DATASET not in EXPECTED_QUERIES:
        raise ValueError(f"Unsupported dataset: {DATASET}")

    if not SEEDS or len(SEEDS) != len(set(SEEDS)) or min(SEEDS) < 0:
        raise ValueError("Invalid seed configuration")

    if not ROUNDS or ROUNDS != list(range(ROUNDS[-1] + 1)):

        raise ValueError(
            "Reachability analysis requires consecutive rounds "
            "starting at round 0"
        )

    if not RUNS.is_dir():
        raise FileNotFoundError(
            f"Run directory not found: {RUNS}"
        )

    if not QRELS_PATH.is_file():
        raise FileNotFoundError(
            f"Qrels not found: {QRELS_PATH}"
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seeds:", SEEDS)
    print("Rounds:", ROUNDS)
    print("Cutoffs:", CUTOFFS)
    print("Relevance threshold:", RELEVANCE_THRESHOLD)
    print("Source:", RUNS)
    print("Qrels:", QRELS_PATH)
    print("Output:", SAVE)

    # Load ground-truth relevance judgments
    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={
            "query_id": str,
            "doc_id": str
        }
    )

    required_columns = {
        "query_id",
        "doc_id",
        "relevance",
        "dataset"
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels CSV columns")

    qrels = qrels[qrels.dataset == DATASET].copy()

    if qrels[["query_id", "doc_id"]].isna().any().any():
        raise ValueError("Missing ground-truth identifiers")

    if qrels.duplicated(["query_id", "doc_id"]).any():
        raise ValueError("Duplicate ground-truth judgments")

    if not qrels.relevance.isin([0, 1, 2, 3]).all():
        raise ValueError("Invalid relevance grades")

    if len(qrels) != EXPECTED_JUDGMENTS[DATASET]:

        raise ValueError(
            f"Expected {EXPECTED_JUDGMENTS[DATASET]} judgments, "
            f"found {len(qrels)}"
        )

    query_ids = set(qrels.query_id)

    if len(query_ids) != EXPECTED_QUERIES[DATASET]:

        raise ValueError(
            f"Expected {EXPECTED_QUERIES[DATASET]} judged queries, "
            f"found {len(query_ids)}"
        )

    # Construct gold-document sets
    gold = (
        qrels[qrels.relevance >= RELEVANCE_THRESHOLD]
        .groupby("query_id")
        .doc_id
        .apply(set)
        .to_dict()
    )

    gold = {
        qid: gold.get(qid, set())
        for qid in sorted(query_ids)
    }

    print("\nGround truth")
    print("Judged queries:", len(query_ids))
    print("Queries with gold documents:", sum(bool(g) for g in gold.values()))
    print("Queries without gold documents:", sum(not g for g in gold.values()))
    print("Gold judgments:", sum(len(g) for g in gold.values()))

    # Analyse retrieval rankings
    rows = []
    source_files = []

    for seed in SEEDS:

        print(f"\nProcessing seed {seed}")

        run = RUNS / (
            f"{DATASET}_{MODEL}__{ABLATION_TAG}batched_s{seed}"
        )

        if not run.is_dir():

            raise FileNotFoundError(
                f"Run directory not found: {run}"
            )

        rankings = {}

        for r in ROUNDS:

            path = run / f"bm25-aug{r}_result_retrieval.trec"

            if not path.is_file():

                raise FileNotFoundError(
                    f"Retrieval file not found: {path}"
                )

            source_files.append(str(path))

            df = pd.read_csv(
                path,
                sep=r"\s+",
                names=[
                    "query_id",
                    "Q0",
                    "doc_id",
                    "rank",
                    "score",
                    "tag"
                ],
                dtype={
                    "query_id": str,
                    "doc_id": str,
                    "rank": int
                }
            )

            # Select judged queries
            df = df[df.query_id.isin(query_ids)].copy()

            missing_queries = query_ids - set(df.query_id)

            if missing_queries:

                raise ValueError(
                    f"Seed {seed}, round {r}: "
                    f"missing queries {sorted(missing_queries)}"
                )

            if df.doc_id.isna().any():

                raise ValueError(
                    f"Seed {seed}, round {r}: missing document IDs"
                )

            if (df["rank"] <= 0).any():

                raise ValueError(
                    f"Seed {seed}, round {r}: invalid ranks"
                )

            if df.duplicated(["query_id", "rank"]).any():

                raise ValueError(
                    f"Seed {seed}, round {r}: duplicate ranks"
                )

            if df.duplicated(["query_id", "doc_id"]).any():

                raise ValueError(
                    f"Seed {seed}, round {r}: duplicate documents"
                )

            if not np.isfinite(df["score"]).all():

                raise ValueError(
                    f"Seed {seed}, round {r}: invalid scores"
                )

            # Select rankings up to the largest cutoff
            df = df[df["rank"] <= MAX_CUTOFF].copy()

            df = df.sort_values(
                ["query_id", "rank"]
            )

            round_rankings = {}

            for qid, group in df.groupby("query_id"):

                ranks = group["rank"].tolist()

                expected_ranks = list(
                    range(1, MAX_CUTOFF + 1)
                )

                if ranks != expected_ranks:

                    raise ValueError(
                        f"Query {qid}, seed {seed}, round {r}: "
                        f"expected complete rankings through "
                        f"rank {MAX_CUTOFF}, found {len(ranks)} documents"
                    )

                round_rankings[qid] = group.doc_id.tolist()

            if set(round_rankings) != query_ids:

                raise ValueError(
                    f"Seed {seed}, round {r}: incomplete query rankings"
                )

            rankings[r] = round_rankings

            print(
                f"Round {r} | "
                f"Queries: {len(round_rankings)} | "
                f"Documents: {len(df)}"
            )

        # Evaluate gold-document reachability
        for qid, g in gold.items():

            for k in CUTOFFS:

                seen = set()
                prev = set()

                for r in ROUNDS:

                    docs = set(
                        rankings[r][qid][:k]
                    )

                    # Currently retrieved gold documents
                    current = docs & g

                    # Gold documents never retrieved before
                    new = current - seen

                    # Previously retrieved gold documents now absent
                    lost = prev - current

                    # Gold documents retained from the previous round
                    retained = current & prev

                    # Previously seen gold documents retrieved again
                    recovered = (current & seen) - prev

                    # Validate gold-document transitions
                    if current != new | retained | recovered:

                        raise ValueError(
                            f"Query {qid}, seed {seed}, round {r}: "
                            "inconsistent gold-document transitions"
                        )

                    if (
                        len(current) !=
                        len(new) + len(retained) + len(recovered)
                    ):

                        raise ValueError(
                            "Gold-document transition categories overlap"
                        )

                    if len(prev) != len(retained) + len(lost):

                        raise ValueError(
                            "Inconsistent retained and lost document counts"
                        )

                    previous_cumulative = len(seen)

                    # Update cumulative retrieval history
                    seen.update(current)

                    if len(seen) != previous_cumulative + len(new):

                        raise ValueError(
                            "Inconsistent cumulative gold-document count"
                        )

                    if not seen.issubset(g):

                        raise ValueError(
                            "Cumulative gold documents exceed ground truth"
                        )

                    # Current-round and cumulative recall
                    recall = (
                        len(current) / len(g)
                        if g else np.nan
                    )

                    cumulative_recall = (
                        len(seen) / len(g)
                        if g else np.nan
                    )

                    rows.append({
                        "query_id": qid,
                        "seed": seed,
                        "cutoff": k,
                        "round": r,
                        "total_gold": len(g),
                        "current_gold": len(current),
                        "new_gold": len(new),
                        "retained_gold": len(retained),
                        "lost_gold": len(lost),
                        "recovered_gold": len(recovered),
                        "cumulative_gold": len(seen),
                        "remaining_unseen_gold": len(g - seen),
                        "recall": recall,
                        "cumulative_recall": cumulative_recall
                    })

                    prev = current

    # Construct per-seed results
    results = pd.DataFrame(rows)

    expected_observations = (
        len(query_ids) *
        len(SEEDS) *
        len(CUTOFFS) *
        len(ROUNDS)
    )

    if len(results) != expected_observations:

        raise ValueError(
            f"Expected {expected_observations} observations, "
            f"found {len(results)}"
        )

    if results.duplicated([
        "query_id",
        "seed",
        "cutoff",
        "round"
    ]).any():

        raise ValueError(
            "Duplicate reachability observations"
        )

    # Validate cumulative recall
    for _, group in results.groupby([
        "query_id",
        "seed",
        "cutoff"
    ]):

        group = group.sort_values("round")

        if (group.cumulative_gold.diff().dropna() < 0).any():

            raise ValueError(
                "Cumulative gold-document count decreased"
            )

        if (
            group.current_gold >
            group.cumulative_gold
        ).any():

            raise ValueError(
                "Current gold count exceeds cumulative gold count"
            )

    metric_columns = [
        column
        for column in results.columns
        if column not in [
            "query_id",
            "seed",
            "cutoff",
            "round"
        ]
    ]

    # Aggregate across seeds for each query
    query_means = (
        results.groupby([
            "query_id",
            "cutoff",
            "round"
        ])[metric_columns]
        .mean()
        .reset_index()
    )

    expected_query_rows = (
        len(query_ids) *
        len(CUTOFFS) *
        len(ROUNDS)
    )

    if len(query_means) != expected_query_rows:

        raise ValueError(
            f"Expected {expected_query_rows} query-level observations, "
            f"found {len(query_means)}"
        )

    # Aggregate across queries
    summary = (
        query_means.groupby([
            "cutoff",
            "round"
        ])[metric_columns]
        .mean()
    )

    std = (
        query_means.groupby([
            "cutoff",
            "round"
        ])[metric_columns]
        .std()
    )

    # Count valid metric observations
    valid_per_seed = (
        results.groupby([
            "cutoff",
            "round"
        ])[metric_columns]
        .count()
    )

    valid_per_query = (
        query_means.groupby([
            "cutoff",
            "round"
        ])[metric_columns]
        .count()
    )

    # Additional discovery diagnostics
    diagnostics = (
        results.groupby(["cutoff", "round"])
        .agg(
            observations=("query_id", "size"),
            total_new_gold=("new_gold", "sum"),
            total_lost_gold=("lost_gold", "sum"),
            total_retained_gold=("retained_gold", "sum"),
            total_recovered_gold=("recovered_gold", "sum"),
            lists_with_new_gold=(
                "new_gold",
                lambda x: int(x.gt(0).sum())
            ),
            lists_without_new_gold=(
                "new_gold",
                lambda x: int(x.eq(0).sum())
            )
        )
    )

    diagnostics["no_new_gold_percent"] = (
        100 *
        diagnostics["lists_without_new_gold"] /
        diagnostics["observations"]
    )

    # Contribution of each expansion round
    discovery = (
        summary.reset_index()[
            ["cutoff", "round", "new_gold"]
        ]
        .copy()
    )

    discovery = discovery[
        discovery["round"] > 0
    ].copy()

    discovery = discovery.rename(
        columns={
            "new_gold": "mean_new_gold"
        }
    )

    discovery["total_expansion_discovery"] = (
        discovery.groupby("cutoff")
        .mean_new_gold
        .transform("sum")
    )

    denominator = discovery[
        "total_expansion_discovery"
    ].replace(0, np.nan)

    discovery["discovery_contribution_percent"] = (
        100 *
        discovery["mean_new_gold"] /
        denominator
    )

    # Save results
    SAVE.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        SAVE / "gold_reachability_per_seed.csv",
        index=False
    )

    query_means.to_csv(
        SAVE / "gold_reachability_per_query.csv",
        index=False
    )

    summary.to_csv(
        SAVE / "gold_reachability_summary.csv"
    )

    std.to_csv(
        SAVE / "gold_reachability_std.csv"
    )

    diagnostics.to_csv(
        SAVE / "gold_reachability_diagnostics.csv"
    )

    discovery.to_csv(
        SAVE / "gold_discovery_contribution.csv",
        index=False
    )

    valid_per_seed.to_csv(
        SAVE / "valid_observations_per_seed.csv"
    )

    valid_per_query.to_csv(
        SAVE / "valid_observations_per_query.csv"
    )

    # Save analysis configuration
    analysis_config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seeds": SEEDS,
        "rounds": ROUNDS,
        "cutoffs": CUTOFFS,
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "experiment_dir": str(OUT),
        "collection_config_path": str(CONFIG_PATH),
        "runs_dir": str(RUNS),
        "qrels_path": str(QRELS_PATH),
        "output_dir": str(SAVE),
        "source_files": source_files,
        "aggregation": {
            "first": "mean_across_seeds_per_query_cutoff_round",
            "second": "mean_across_queries_per_cutoff_round",
            "standard_deviation": "sample_std_across_query_means",
            "missing_values": "excluded_from_mean_and_std"
        },
        "metric_definitions": {
            "total_gold": (
                "Number of known gold documents for the query"
            ),
            "current_gold": (
                "Gold documents retrieved in the current round"
            ),
            "new_gold": (
                "Gold documents retrieved for the first time"
            ),
            "retained_gold": (
                "Gold documents present in both current and "
                "previous rounds"
            ),
            "lost_gold": (
                "Gold documents present in the previous round "
                "but absent from the current round"
            ),
            "recovered_gold": (
                "Previously seen gold documents absent from "
                "the previous round but present in the current round"
            ),
            "cumulative_gold": (
                "Unique gold documents retrieved across all "
                "rounds up to and including the current round"
            ),
            "remaining_unseen_gold": (
                "Known gold documents never retrieved"
            ),
            "recall": (
                "Current gold count divided by total gold count"
            ),
            "cumulative_recall": (
                "Cumulative gold count divided by total gold count"
            ),
            "discovery_contribution_percent": (
                "Mean newly discovered gold documents in an "
                "expansion round divided by total mean discovery "
                "across expansion rounds, excluding round 0"
            )
        },
        "summary": {
            "judged_queries": len(query_ids),
            "queries_with_gold_documents": sum(
                bool(g) for g in gold.values()
            ),
            "experimental_runs": len(SEEDS),
            "retrieval_stages": len(ROUNDS),
            "retrieval_cutoffs": len(CUTOFFS),
            "observations": len(results),
            "query_level_observations": len(query_means)
        }
    }

    with (SAVE / "config.json").open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            analysis_config,
            f,
            indent=4
        )

    # Print results
    for k in CUTOFFS:

        print(f"\nTop {k}")

        print(
            summary.loc[k]
            .round(4)
            .T
            .to_string()
        )

    print("\nDiscovery contribution across expansion rounds")

    print(
        discovery.round(4).to_string(index=False)
    )

    print("\nSummary")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Queries:", len(query_ids))
    print("Seeds:", len(SEEDS))
    print("Rounds:", len(ROUNDS))
    print("Cutoffs:", CUTOFFS)
    print("Total observations:", len(results))
    print("Query-level observations:", len(query_means))

    print("\nSaved to:", SAVE)
    print("Gold reachability analysis completed")


if __name__ == "__main__":
    main()
