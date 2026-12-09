import argparse
import json
import math
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd


def main():

    parser = argparse.ArgumentParser(
        description="Analyse BRIGHT gold-document reachability"
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0915/retrieval_analysis_bright"
        ),
    )

    parser.add_argument(
        "--experiment-dir",
        type=Path,
        default=Path(
            "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
    )

    args = parser.parse_args()

    BASE = args.base_dir
    EXP = BASE / args.experiment_dir

    CUTOFFS = [5, 10, 100, 1000]
    ROUNDS = [0, 1, 2, 3]
    MODEL = "Qwen3.6"
    SEED = 0
    RELEVANCE_THRESHOLD = 1

    DOMAINS = {
        "biology": 103,
        "earth_science": 116,
        "economics": 103,
        "psychology": 101,
        "robotics": 101,
        "stackoverflow": 117,
        "sustainable_living": 108,
    }

    EXPECTED_JUDGMENTS = {
        "biology": 391,
        "earth_science": 588,
        "economics": 800,
        "psychology": 692,
        "robotics": 521,
        "stackoverflow": 569,
        "sustainable_living": 576,
    }

    OUT = EXP / "gold_reachability_rel1_k5-10-100-1000"

    if OUT.exists():
        raise FileExistsError(
            f"Output directory already exists: {OUT}"
        )

    config_path = EXP / "config.json"

    config = json.loads(config_path.read_text())

    expected_config = {
        "dataset": "bright",
        "model": MODEL,
        "seed": SEED,
        "rounds": ROUNDS,
        "domains": DOMAINS,
        "relevance_threshold": RELEVANCE_THRESHOLD,
    }

    for key, value in expected_config.items():

        if config.get(key) != value:
            raise ValueError(
                f"Configuration mismatch: {key}"
            )

    RUNS = Path(config["runs_dir"])
    QRELS_PATH = Path(config["qrels_file"])

    if not RUNS.is_dir():
        raise FileNotFoundError(RUNS)

    if not QRELS_PATH.is_file():
        raise FileNotFoundError(QRELS_PATH)

    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={
            "domain": str,
            "query_id": str,
            "doc_id": str,
        },
        keep_default_na=False,
    )

    required_columns = {
        "dataset",
        "domain",
        "query_id",
        "doc_id",
        "relevance",
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels columns")

    if set(qrels["dataset"]) != {"bright"}:
        raise ValueError("Unexpected dataset")

    if not qrels["relevance"].eq(1).all():
        raise ValueError("Unexpected relevance grades")

    if qrels[
        ["domain", "query_id", "doc_id"]
    ].eq("").any().any():
        raise ValueError("Empty qrels identifiers")

    if qrels.duplicated(
        ["domain", "query_id", "doc_id"]
    ).any():
        raise ValueError("Duplicate gold judgments")

    if qrels.groupby("domain").size().to_dict() != EXPECTED_JUDGMENTS:
        raise ValueError("Unexpected judgment counts")

    if (
        qrels.groupby("domain")["query_id"]
        .nunique().to_dict() != DOMAINS
    ):
        raise ValueError("Unexpected query counts")

    gold = (
        qrels[qrels.relevance >= RELEVANCE_THRESHOLD]
        .groupby(["domain", "query_id"])
        .doc_id.apply(set)
        .to_dict()
    )

    if len(gold) != 749:
        raise ValueError("Unexpected query count")

    if sum(map(len, gold.values())) != 4137:
        raise ValueError("Unexpected gold judgment count")

    if not all(gold.values()):
        raise ValueError("Queries without gold documents")

    rows = []
    source_files = []
    total_ranking_occurrences = 0

    print("Dataset: BRIGHT")
    print("Model:", MODEL)
    print("Seed:", SEED)
    print("Queries:", len(gold))
    print("Gold judgments:", len(qrels))
    print("Cutoffs:", CUTOFFS)

    for domain in DOMAINS:

        run_dir = RUNS / f"{domain}_{MODEL}__batched_s{SEED}"

        qids = sorted(
            qid for d, qid in gold if d == domain
        )

        rankings = {}

        for r in ROUNDS:

            path = (
                run_dir /
                f"bm25-aug{r}_result_retrieval.trec"
            )

            source_files.append(str(path))

            grouped = defaultdict(list)

            with path.open() as f:

                for line_number, line in enumerate(f, 1):

                    fields = line.split()

                    if len(fields) != 6:
                        raise ValueError(
                            f"{path}:{line_number}: invalid TREC row"
                        )

                    qid, _, docid, rank, score, _ = fields

                    rank = int(rank)
                    score = float(score)

                    if rank <= 0 or not math.isfinite(score):
                        raise ValueError(
                            f"{path}:{line_number}: invalid rank or score"
                        )

                    grouped[qid].append((rank, docid))

                    total_ranking_occurrences += 1

            if set(grouped) != set(qids):
                raise ValueError(
                    f"{domain} R{r}: query set mismatch"
                )

            for qid, items in grouped.items():

                items.sort()

                if len(items) != 1000:
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: incomplete ranking"
                    )

                if [x[0] for x in items] != list(range(1, 1001)):
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: invalid ranks"
                    )

                docs = [x[1] for x in items]

                if len(set(docs)) != 1000:
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: duplicate documents"
                    )

                rankings[(qid, r)] = docs

        for qid in qids:

            g = gold[(domain, qid)]

            for k in CUTOFFS:

                seen = set()
                prev = set()

                for r in ROUNDS:

                    docs = set(rankings[(qid, r)][:k])

                    current = docs & g

                    new = current - seen
                    lost = prev - current
                    retained = current & prev
                    recovered = (current & seen) - prev

                    if current != new | retained | recovered:
                        raise ValueError(
                            "Inconsistent gold transitions"
                        )

                    if len(current) != (
                        len(new)
                        + len(retained)
                        + len(recovered)
                    ):
                        raise ValueError(
                            "Overlapping transition categories"
                        )

                    if len(prev) != len(retained) + len(lost):
                        raise ValueError(
                            "Inconsistent retained and lost counts"
                        )

                    previous_cumulative = len(seen)

                    seen.update(current)

                    if len(seen) != previous_cumulative + len(new):
                        raise ValueError(
                            "Inconsistent cumulative gold count"
                        )

                    if not seen.issubset(g):
                        raise ValueError(
                            "Cumulative documents exceed gold set"
                        )

                    rows.append({
                        "dataset": "bright",
                        "domain": domain,
                        "model": MODEL,
                        "seed": SEED,
                        "query_id": qid,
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
                        "recall": len(current) / len(g),
                        "cumulative_recall": len(seen) / len(g),
                    })

                    prev = current

        print(
            f"{domain}: {len(qids)} queries completed",
            flush=True,
        )

    results = pd.DataFrame(rows)

    expected_observations = (
        len(gold) * len(CUTOFFS) * len(ROUNDS)
    )

    if len(results) != expected_observations:
        raise ValueError("Unexpected observation count")

    if total_ranking_occurrences != 2996000:
        raise ValueError("Unexpected ranking occurrence count")

    key_columns = [
        "domain",
        "query_id",
        "seed",
        "cutoff",
        "round",
    ]

    if results.duplicated(key_columns).any():
        raise ValueError("Duplicate reachability observations")

    expected_keys = {
        (domain, qid, SEED, k, r)
        for domain, qid in gold
        for k in CUTOFFS
        for r in ROUNDS
    }

    actual_keys = set(
        results[key_columns].itertuples(
            index=False, name=None
        )
    )

    if actual_keys != expected_keys:
        raise ValueError("Incomplete observation grid")

    for _, group in results.groupby(
        ["domain", "query_id", "seed", "cutoff"]
    ):

        group = group.sort_values("round")

        if (group.cumulative_gold.diff().dropna() < 0).any():
            raise ValueError("Cumulative gold count decreased")

        if (group.current_gold > group.cumulative_gold).any():
            raise ValueError("Current gold exceeds cumulative gold")

        if (group.cumulative_gold > group.total_gold).any():
            raise ValueError("Cumulative gold exceeds total gold")

    for column in ["recall", "cumulative_recall"]:

        if not results[column].between(0, 1).all():
            raise ValueError(f"Invalid values: {column}")

    baseline = results[results["round"] == 0]

    if not baseline["current_gold"].eq(
        baseline["new_gold"]
    ).all():
        raise ValueError("Invalid baseline discovery")

    if not baseline["current_gold"].eq(
        baseline["cumulative_gold"]
    ).all():
        raise ValueError("Invalid baseline cumulative count")

    if not baseline[
        ["retained_gold", "lost_gold", "recovered_gold"]
    ].eq(0).all().all():
        raise ValueError("Invalid baseline transitions")

    for metric in ["current_gold", "cumulative_gold"]:

        wide = results.pivot(
            index=["domain", "query_id", "round"],
            columns="cutoff",
            values=metric,
        )[CUTOFFS]

        if (wide.diff(axis=1).iloc[:, 1:] < 0).any().any():
            raise ValueError(
                f"Non-monotonic cutoff coverage: {metric}"
            )

    validation_rows = []

    for k in [5, 10]:

        semantic_path = (
            EXP /
            f"semantic_similarity_rel1_k{k}" /
            "semantic_similarity_per_query.csv"
        )

        semantic = pd.read_csv(
            semantic_path,
            dtype={
                "domain": str,
                "query_id": str,
            },
            keep_default_na=False,
        )

        semantic = semantic[
            [
                "domain",
                "query_id",
                "round",
                "gold_hits",
                f"gold_recall_at_{k}",
            ]
        ]

        reachability = results[
            results["cutoff"] == k
        ][
            [
                "domain",
                "query_id",
                "round",
                "current_gold",
                "recall",
            ]
        ]

        merged = reachability.merge(
            semantic,
            on=["domain", "query_id", "round"],
            how="outer",
            validate="one_to_one",
            indicator=True,
        )

        if len(merged) != 2996:
            raise ValueError("Semantic validation count mismatch")

        if not merged["_merge"].eq("both").all():
            raise ValueError("Semantic validation key mismatch")

        hits_match = merged["current_gold"].eq(
            merged["gold_hits"]
        )

        recall_match = np.isclose(
            merged["recall"],
            merged[f"gold_recall_at_{k}"],
            rtol=0,
            atol=1e-10,
        )

        if not hits_match.all() or not recall_match.all():
            raise ValueError(
                f"Semantic and reachability metrics differ at k={k}"
            )

        validation_rows.append({
            "cutoff": k,
            "observations": len(merged),
            "gold_hits_matches": int(hits_match.sum()),
            "recall_matches": int(recall_match.sum()),
            "status": "passed",
        })

        print(
            f"Semantic validation k={k}: "
            f"{len(merged)}/2996 passed"
        )

    metrics = [
        "total_gold",
        "current_gold",
        "new_gold",
        "retained_gold",
        "lost_gold",
        "recovered_gold",
        "cumulative_gold",
        "remaining_unseen_gold",
        "recall",
        "cumulative_recall",
    ]

    query_means = (
        results.groupby(
            ["domain", "query_id", "cutoff", "round"]
        )[metrics]
        .mean()
        .reset_index()
    )

    if len(query_means) != expected_observations:
        raise ValueError("Unexpected query-level count")

    domain_group = query_means.groupby(
        ["domain", "cutoff", "round"]
    )

    pooled_group = query_means.groupby(
        ["cutoff", "round"]
    )

    summary = domain_group[metrics].mean().reset_index()

    domain_std = domain_group[metrics].std().reset_index()

    domain_valid = domain_group[metrics].count().reset_index()

    macro = (
        summary.groupby(
            ["cutoff", "round"]
        )[metrics].mean().reset_index()
    )

    pooled = pooled_group[metrics].mean().reset_index()

    pooled_std = pooled_group[metrics].std().reset_index()

    pooled_valid = pooled_group[metrics].count().reset_index()

    if len(summary) != 112:
        raise ValueError("Incomplete domain summaries")

    if len(macro) != 16 or len(pooled) != 16:
        raise ValueError("Incomplete aggregate summaries")

    def diagnostics(group_columns):

        table = (
            results.groupby(group_columns)
            .agg(
                observations=("query_id", "size"),
                total_new_gold=("new_gold", "sum"),
                total_lost_gold=("lost_gold", "sum"),
                total_retained_gold=("retained_gold", "sum"),
                total_recovered_gold=("recovered_gold", "sum"),
                lists_with_new_gold=(
                    "new_gold",
                    lambda x: int(x.gt(0).sum()),
                ),
                lists_without_new_gold=(
                    "new_gold",
                    lambda x: int(x.eq(0).sum()),
                ),
            )
            .reset_index()
        )

        table["no_new_gold_percent"] = (
            100
            * table["lists_without_new_gold"]
            / table["observations"]
        )

        return table

    domain_diagnostics = diagnostics(
        ["domain", "cutoff", "round"]
    )

    pooled_diagnostics = diagnostics(
        ["cutoff", "round"]
    )

    macro_diagnostics = (
        domain_diagnostics.groupby(
            ["cutoff", "round"]
        )[["no_new_gold_percent"]]
        .mean()
        .reset_index()
    )

    discovery = []

    tables = [
        ("macro", macro),
        ("pooled", pooled),
    ]

    tables.extend(
        (domain, table)
        for domain, table in summary.groupby("domain")
    )

    for scope, table in tables:

        for k in CUTOFFS:

            subset = table[
                (table["cutoff"] == k)
                & (table["round"] > 0)
            ]

            total = subset["new_gold"].sum()

            for row in subset.itertuples():

                discovery.append({
                    "aggregation": scope,
                    "cutoff": k,
                    "round": row.round,
                    "mean_new_gold": row.new_gold,
                    "total_expansion_discovery": total,
                    "discovery_contribution_percent": (
                        100 * row.new_gold / total
                        if total > 0 else np.nan
                    ),
                })

    discovery = pd.DataFrame(discovery)

    for _, group in discovery.groupby(
        ["aggregation", "cutoff"]
    ):

        if group["total_expansion_discovery"].iloc[0] > 0:

            if not np.isclose(
                group["discovery_contribution_percent"].sum(),
                100.0,
            ):
                raise ValueError("Invalid discovery contributions")

    analysis_config = {
        "dataset": "bright",
        "model": MODEL,
        "seed": SEED,
        "rounds": ROUNDS,
        "cutoffs": CUTOFFS,
        "domains": DOMAINS,
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "query_identity": ["domain", "query_id"],
        "document_identity": ["domain", "doc_id"],
        "ranking_order": "recorded_trec_rank",
        "experiment_dir": str(EXP),
        "collection_config_path": str(config_path),
        "runs_dir": str(RUNS),
        "qrels_path": str(QRELS_PATH),
        "output_dir": str(OUT),
        "source_files": source_files,
        "aggregation": {
            "query": "mean_across_seeds",
            "domain": "mean_across_queries_within_domain",
            "macro": "equal_weight_mean_across_domains",
            "pooled": "mean_across_all_queries",
            "standard_deviation": "sample_std_across_queries",
        },
        "metric_definitions": {
            "total_gold": "Number of known gold documents",
            "current_gold": "Gold documents in current top-k",
            "new_gold": "Gold documents never retrieved previously",
            "retained_gold": "Gold present in current and previous round",
            "lost_gold": "Previous gold absent from current round",
            "recovered_gold": (
                "Previously seen gold absent from previous round "
                "but present in current round"
            ),
            "cumulative_gold": (
                "Unique gold retrieved through current round"
            ),
            "remaining_unseen_gold": (
                "Gold absent from cumulative history"
            ),
            "recall": "Current gold divided by total gold",
            "cumulative_recall": (
                "Cumulative gold divided by total gold"
            ),
            "discovery_contribution_percent": (
                "Round mean new gold divided by sum of expansion-round "
                "mean new gold, excluding baseline"
            ),
        },
        "summary": {
            "queries": len(gold),
            "gold_judgments": len(qrels),
            "ranking_occurrences": total_ranking_occurrences,
            "observations": len(results),
            "query_level_observations": len(query_means),
            "domain_summary_rows": len(summary),
            "semantic_validation_observations": sum(
                row["observations"] for row in validation_rows
            ),
        },
    }

    OUT.mkdir()

    outputs = {
        "gold_reachability_per_seed.csv": results,
        "gold_reachability_per_query.csv": query_means,
        "gold_reachability_summary.csv": summary,
        "gold_reachability_macro.csv": macro,
        "gold_reachability_pooled.csv": pooled,
        "gold_discovery_contribution.csv": discovery,
        "gold_reachability_domain_std.csv": domain_std,
        "gold_reachability_pooled_std.csv": pooled_std,
        "gold_reachability_domain_diagnostics.csv": domain_diagnostics,
        "gold_reachability_pooled_diagnostics.csv": pooled_diagnostics,
        "gold_reachability_macro_diagnostics.csv": macro_diagnostics,
        "valid_observations_per_domain.csv": domain_valid,
        "valid_observations_pooled.csv": pooled_valid,
        "semantic_reachability_validation.csv": pd.DataFrame(
            validation_rows
        ),
    }

    for filename, table in outputs.items():

        table.to_csv(
            OUT / filename,
            index=False,
        )

    with (OUT / "config.json").open("x") as f:

        json.dump(
            analysis_config,
            f,
            indent=2,
        )

    print("\nTotal observations:", len(results))

    print("\nMacro cumulative recall")
    print(
        macro.pivot(
            index="cutoff",
            columns="round",
            values="cumulative_recall",
        ).round(4).to_string()
    )

    print("\nMacro new gold documents")
    print(
        macro.pivot(
            index="cutoff",
            columns="round",
            values="new_gold",
        ).round(4).to_string()
    )

    print("\nMacro discovery contribution (%)")
    print(
        discovery[
            discovery["aggregation"] == "macro"
        ].pivot(
            index="cutoff",
            columns="round",
            values="discovery_contribution_percent",
        ).round(2).to_string()
    )

    print("\nQueries without new gold (%)")
    print(
        pooled_diagnostics.pivot(
            index="cutoff",
            columns="round",
            values="no_new_gold_percent",
        ).round(2).to_string()
    )

    print("\nSaved:", OUT)
    print("All reachability checks passed")


if __name__ == "__main__":
    main()
