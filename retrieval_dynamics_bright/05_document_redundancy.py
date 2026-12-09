import json
from pathlib import Path
from collections import Counter

import numpy as np
import pandas as pd

BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

EXP = BASE / "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

RUNS = Path("/scratch-shared/scur0920/thinkqe/outputs")

OUT = EXP / "document_redundancy_trajectory_context5_filter-enabled"

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}

K = 5

BLACKLISTED = "blacklisted"

NEW_BLACKLIST = (
    "top_k_two_rounds_ago (added to blacklist)"
)


def context_metrics(current, previous, history):
    n = len(current)

    repeated_history = sum(
        item in history for item in current
    )

    repeated_previous = (
        sum(item in previous for item in current)
        if previous is not None
        else np.nan
    )

    return {
        "repeated_previous_context": repeated_previous,
        "repeated_historical_context": (
            repeated_history
            if previous is not None
            else np.nan
        ),
        "new_context_passages": n - repeated_history,
        "context_repetition_rate": (
            repeated_history / n
            if previous is not None
            else np.nan
        ),
        "unique_context_passages": len(set(current)),
        "within_context_duplicates": n - len(set(current)),
        "within_context_duplicate_rate": (
            (n - len(set(current))) / n
        ),
    }


def main():
    if OUT.exists():
        raise FileExistsError(OUT)

    validation_dir = (
        EXP / "filtering_reconstruction_validation"
    )

    with open(validation_dir / "config.json") as f:
        validation_config = json.load(f)

    assert validation_config[
        "filtering_decisions_equivalent"
    ] is True

    assert validation_config["exact_text_matches"] == 2247
    assert validation_config["exact_text_mismatches"] == 0

    validation = pd.read_csv(
        validation_dir / "validation_per_query.csv",
        dtype={"query_id": str}
    )

    assert len(validation) == 2247
    assert validation["all_match"].all()

    assert not validation.duplicated(
        ["domain", "query_id", "round"]
    ).any()

    validation = validation.set_index(
        ["domain", "query_id", "round"]
    )

    passages = pd.read_parquet(
        EXP / "passage_texts"
        / "candidate_passage_texts.parquet"
    )

    assert len(passages) == 50512

    assert not passages.duplicated(
        ["domain", "doc_id"]
    ).any()

    texts = {
        (domain, docid): text
        for domain, docid, text in passages[
            ["domain", "doc_id", "passage_text"]
        ].itertuples(index=False, name=None)
    }

    qrels = pd.read_csv(
        BASE / "ground_truth_qrels.csv",
        dtype={"query_id": str, "doc_id": str}
    )

    qrels = qrels[qrels["relevance"] >= 1]

    gold = {
        (domain, qid): set(group["doc_id"])
        for (domain, qid), group in qrels.groupby(
            ["domain", "query_id"]
        )
    }

    assert len(gold) == 749
    assert len(qrels) == 4137

    records = []

    for domain, expected_queries in DOMAINS.items():

        run = RUNS / f"{domain}_Qwen3.6__batched_s0"

        query_ids = set()

        with open(run / "trajectory.jsonl") as f:
            for line in f:

                q = json.loads(line)

                qid = str(q["query_id"])

                assert qid not in query_ids
                query_ids.add(qid)

                rounds = {
                    r["round"]: r
                    for r in q["rounds"]
                }

                assert len(q["rounds"]) == 4
                assert set(rounds) == {0, 1, 2, 3}

                previous_texts = None
                previous_ids = None

                historical_texts = set()
                historical_ids = set()

                blacklist_texts = set()
                blacklist_ids = set()

                query_gold = gold[(domain, qid)]

                for r in [1, 2, 3]:

                    v = validation.loc[(domain, qid, r)]

                    assert bool(v["all_match"])

                    feedback = rounds[r]

                    accepted_ids = feedback[
                        "llm_input_docids"
                    ]

                    skipped = feedback[
                        "skipped_by_filter"
                    ]

                    candidates = rounds[r - 1][
                        "top_docids"
                    ]

                    accepted_texts = [
                        texts[(domain, docid)]
                        for docid in accepted_ids
                    ]

                    assert len(accepted_ids) == K
                    assert len(set(accepted_ids)) == K

                    inspected = len(accepted_ids) + len(skipped)

                    reasons = Counter(
                        s["reason"] for s in skipped
                    )

                    assert set(reasons).issubset(
                        {BLACKLISTED, NEW_BLACKLIST}
                    )

                    for s in skipped:

                        assert (
                            candidates[s["rank"] - 1]
                            == s["docid"]
                        )

                        if s["reason"] == NEW_BLACKLIST:
                            blacklist_texts.add(
                                texts[(domain, s["docid"])]
                            )

                            blacklist_ids.add(s["docid"])

                    assert len(blacklist_texts) == int(
                        v["text_blacklist_size"]
                    )

                    assert inspected == int(
                        v["expected_inspected"]
                    )

                    raw_ids = candidates[:K]

                    raw_texts = [
                        texts[(domain, docid)]
                        for docid in raw_ids
                    ]

                    if r >= 2:

                        prior_raw_ids = rounds[r - 2][
                            "top_docids"
                        ][:K]

                        prior_raw_texts = {
                            texts[(domain, docid)]
                            for docid in prior_raw_ids
                        }

                        raw_overlap_text = sum(
                            text in prior_raw_texts
                            for text in raw_texts
                        )

                        raw_overlap_ids = len(
                            set(raw_ids)
                            & set(prior_raw_ids)
                        )

                    else:
                        raw_overlap_text = np.nan
                        raw_overlap_ids = np.nan

                    text_metrics = context_metrics(
                        accepted_texts,
                        previous_texts,
                        historical_texts
                    )

                    id_metrics = context_metrics(
                        accepted_ids,
                        previous_ids,
                        historical_ids
                    )

                    gold_hits = len(
                        set(accepted_ids) & query_gold
                    )

                    row = {
                        "dataset": "bright",
                        "domain": domain,
                        "model": "Qwen3.6",
                        "seed": 0,
                        "query_id": qid,
                        "round": r,
                        "available_candidates": len(candidates),
                        "inspected_candidates": inspected,
                        "accepted_passages": len(accepted_ids),
                        "blacklist_rejections": reasons[
                            BLACKLISTED
                        ],
                        "new_blacklist_additions": reasons[
                            NEW_BLACKLIST
                        ],
                        "total_rejected": len(skipped),
                        "rejection_rate": len(skipped) / inspected,
                        "blacklist_size_text": len(blacklist_texts),
                        "blacklist_size_added_docids": len(
                            blacklist_ids
                        ),
                        "raw_topk_overlap": raw_overlap_text,
                        "raw_topk_overlap_docids": raw_overlap_ids,
                        "raw_topk_unique_texts": len(set(raw_texts)),
                        "context_gold_hits": gold_hits,
                        "context_precision": gold_hits / K,
                        "context_gold_recall": (
                            gold_hits / len(query_gold)
                        ),
                        **text_metrics,
                        **{
                            key + "_docids": value
                            for key, value in id_metrics.items()
                        },
                    }

                    row["context_has_duplicate_texts"] = int(
                        row["within_context_duplicates"] > 0
                    )

                    assert (
                        row["blacklist_rejections"]
                        + row["new_blacklist_additions"]
                        == row["total_rejected"]
                    )

                    assert (
                        row["total_rejected"] + K
                        == inspected
                    )

                    assert (
                        row["unique_context_passages"]
                        == int(v["unique_feedback_texts"])
                    )

                    assert (
                        row["within_context_duplicates"]
                        == int(
                            v["within_feedback_duplicate_texts"]
                        )
                    )

                    if r >= 2:

                        assert (
                            row["repeated_historical_context"]
                            + row["new_context_passages"]
                            == K
                        )

                        assert (
                            row["repeated_previous_context"]
                            <= row["repeated_historical_context"]
                        )

                        assert (
                            row["repeated_historical_context"]
                            >= row[
                                "repeated_historical_context_docids"
                            ]
                        )

                    records.append(row)

                    previous_texts = accepted_texts
                    previous_ids = accepted_ids

                    historical_texts.update(accepted_texts)
                    historical_ids.update(accepted_ids)

        assert len(query_ids) == expected_queries

        print(
            domain,
            "queries:", len(query_ids),
            "feedback events:", len(query_ids) * 3,
            flush=True
        )

    results = pd.DataFrame(records)

    assert len(results) == 2247

    assert not results.duplicated(
        ["domain", "query_id", "round"]
    ).any()

    assert results.groupby(
        ["domain", "query_id"]
    ).size().eq(3).all()

    assert results["context_has_duplicate_texts"].sum() == 240

    first = results[results["round"] == 1]

    assert first["total_rejected"].eq(0).all()
    assert first["inspected_candidates"].eq(K).all()
    assert first["new_context_passages"].eq(K).all()

    identifiers = {
        "dataset", "domain", "model",
        "seed", "query_id", "round"
    }

    metrics = [
        col for col in results.columns
        if col not in identifiers
    ]

    domain_summary = (
        results.groupby(["domain", "round"])[metrics]
        .mean()
        .reset_index()
    )

    domain_std = (
        results.groupby(["domain", "round"])[metrics]
        .std(ddof=1)
        .reset_index()
    )

    macro = (
        domain_summary.groupby("round")[metrics]
        .mean()
        .reset_index()
    )

    pooled = (
        results.groupby("round")[metrics]
        .mean()
        .reset_index()
    )

    pooled_std = (
        results.groupby("round")[metrics]
        .std(ddof=1)
        .reset_index()
    )

    valid_domain = (
        results.groupby(["domain", "round"])[metrics]
        .count()
        .reset_index()
    )

    valid_pooled = (
        results.groupby("round")[metrics]
        .count()
        .reset_index()
    )

    valid_macro = (
        domain_summary.groupby("round")[metrics]
        .count()
        .reset_index()
    )

    count_metrics = [
        "inspected_candidates",
        "accepted_passages",
        "blacklist_rejections",
        "new_blacklist_additions",
        "total_rejected",
        "within_context_duplicates",
        "context_has_duplicate_texts",
    ]

    totals = (
        results.groupby(["domain", "round"])[count_metrics]
        .sum()
        .reset_index()
    )

    assert len(domain_summary) == 21
    assert len(macro) == len(pooled) == 3

    OUT.mkdir(parents=True, exist_ok=False)

    outputs = {
        "redundancy_per_query.csv": results,
        "redundancy_per_seed.csv": results,
        "redundancy_summary.csv": domain_summary,
        "redundancy_std.csv": domain_std,
        "redundancy_macro.csv": macro,
        "redundancy_pooled.csv": pooled,
        "redundancy_pooled_std.csv": pooled_std,
        "redundancy_totals.csv": totals,
        "valid_observations_per_domain.csv": valid_domain,
        "valid_observations_pooled.csv": valid_pooled,
        "valid_domains_macro.csv": valid_macro,
    }

    for filename, frame in outputs.items():
        frame.to_csv(OUT / filename, index=False)

    metadata = {
        "dataset": "bright",
        "model": "Qwen3.6",
        "seed": 0,
        "queries": 749,
        "observations": 2247,
        "feedback_rounds": [1, 2, 3],
        "context_k": K,
        "filter_enabled": True,
        "feedback_source": "recorded_trajectory",
        "filtering_unit": "exact_passage_text",
        "comparison_unit": "exact_passage_text",
        "additional_comparison_unit": "document_id",
        "historical_context": "all earlier accepted feedback",
        "repetition_counting": "feedback slot occurrences",
        "raw_overlap_text_counting": "current slot occurrences",
        "raw_overlap_id_counting": "set intersection",
        "new_context_passages": (
            "slots whose text or ID is absent from earlier feedback"
        ),
        "within_context_duplicates": (
            "feedback slots minus unique passage texts"
        ),
        "blacklist_size_added_docids": (
            "IDs recorded when a new text was blacklisted"
        ),
        "within_round_deduplication": False,
        "relevance_threshold": 1,
        "gold_identity": "document_id",
        "filtering_decisions_equivalent": True,
        "original_corpus_equivalence_verified": False,
        "macro_aggregation": "equal domain weights",
        "pooled_aggregation": "equal query weights",
        "round1_historical_repetition": "undefined",
        "standard_deviation_ddof": 1,
        "corpus_revision": validation_config["corpus_revision"],
        "source_commit": validation_config["source_commit"],
    }

    with open(OUT / "config.json", "w") as f:
        json.dump(metadata, f, indent=2)

    selected = [
        "round",
        "inspected_candidates",
        "total_rejected",
        "rejection_rate",
        "blacklist_size_text",
        "raw_topk_overlap",
        "repeated_previous_context",
        "repeated_historical_context",
        "new_context_passages",
        "context_repetition_rate",
        "context_repetition_rate_docids",
        "unique_context_passages",
        "within_context_duplicates",
        "context_has_duplicate_texts",
    ]

    print()
    print("Macro averages")
    print(macro[selected].round(4).to_string(index=False))

    print()
    print("Pooled averages")
    print(pooled[selected].round(4).to_string(index=False))

    print()
    print("Observations:", len(results))
    print("Feedback events with duplicate texts:", 240)
    print("Saved to:", OUT)
    print("All redundancy checks passed")


if __name__ == "__main__":
    main()
