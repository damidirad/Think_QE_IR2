import json
from pathlib import Path
from collections import Counter

import pandas as pd

BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

EXP = BASE / "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

RUNS = Path("/scratch-shared/scur0920/thinkqe/outputs")

OUT = EXP / "filtering_reconstruction_validation"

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


def reconstruct_filtering(
    candidates,
    history,
    blacklist,
    context_k
):
    accepted = []
    skipped = []

    for rank, (docid, passage) in enumerate(
        candidates, start=1
    ):
        if passage in blacklist:
            skipped.append({
                "docid": docid,
                "rank": rank,
                "reason": "blacklisted",
            })
            continue

        if passage in history:
            blacklist.add(passage)

            skipped.append({
                "docid": docid,
                "rank": rank,
                "reason": (
                    "top_k_two_rounds_ago "
                    "(added to blacklist)"
                ),
            })
            continue

        accepted.append(docid)

        if len(accepted) >= context_k:
            break

    return accepted, skipped


def main():
    if OUT.exists():
        raise FileExistsError(OUT)

    source = EXP / "passage_texts"

    with open(source / "config.json") as f:
        extraction_config = json.load(f)

    df = pd.read_parquet(
        source / "candidate_passage_texts.parquet"
    )

    assert len(df) == 50512

    assert not df.duplicated(
        ["domain", "doc_id"]
    ).any()

    texts = {
        (domain, docid): text
        for domain, docid, text in df[
            ["domain", "doc_id", "passage_text"]
        ].itertuples(index=False, name=None)
    }

    assert len(texts) == 50512

    records = []
    mismatches = []

    for domain, expected_queries in DOMAINS.items():

        run = RUNS / f"{domain}_Qwen3.6__batched_s0"

        with open(run / "run_config.json") as f:
            config = json.load(f)

        args = config.get("args", config)

        assert args["keep_passage_num"] == K
        assert args["use_passage_filter"] is True
        assert args["answer_key"] == "contents"
        assert args["num_interaction"] == 3

        query_ids = set()
        domain_records = []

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

                text_blacklist = set()
                id_blacklist = set()

                for r in [1, 2, 3]:

                    candidate_ids = rounds[r - 1][
                        "top_docids"
                    ]

                    assert len(candidate_ids) == 100
                    assert len(set(candidate_ids)) == 100

                    candidates = [
                        (
                            docid,
                            texts[(domain, docid)]
                        )
                        for docid in candidate_ids
                    ]

                    if r >= 2:
                        history_ids = set(
                            rounds[r - 2]["top_docids"][:K]
                        )

                        history_texts = {
                            texts[(domain, docid)]
                            for docid in history_ids
                        }

                    else:
                        history_ids = set()
                        history_texts = set()

                    expected_accepted = rounds[r][
                        "llm_input_docids"
                    ]

                    expected_skipped = rounds[r][
                        "skipped_by_filter"
                    ]

                    assert len(expected_accepted) == K

                    expected_inspected = (
                        len(expected_accepted)
                        + len(expected_skipped)
                    )

                    assert expected_inspected <= 100

                    skipped_ranks = [
                        s["rank"]
                        for s in expected_skipped
                    ]

                    assert len(skipped_ranks) == len(
                        set(skipped_ranks)
                    )

                    assert skipped_ranks == sorted(
                        skipped_ranks
                    )

                    for s in expected_skipped:
                        assert (
                            1 <= s["rank"]
                            <= expected_inspected
                        )

                        assert (
                            candidate_ids[s["rank"] - 1]
                            == s["docid"]
                        )

                    expected_from_ranks = [
                        docid
                        for rank, docid in enumerate(
                            candidate_ids[:expected_inspected],
                            start=1
                        )
                        if rank not in set(skipped_ranks)
                    ]

                    assert (
                        expected_from_ranks
                        == expected_accepted
                    )

                    accepted, skipped = reconstruct_filtering(
                        candidates,
                        history_texts,
                        text_blacklist,
                        K
                    )

                    id_accepted, id_skipped = (
                        reconstruct_filtering(
                            [
                                (docid, docid)
                                for docid in candidate_ids
                            ],
                            history_ids,
                            id_blacklist,
                            K
                        )
                    )

                    inspected = (
                        len(accepted) + len(skipped)
                    )

                    accepted_match = (
                        accepted == expected_accepted
                    )

                    skipped_match = (
                        skipped == expected_skipped
                    )

                    inspected_match = (
                        inspected == expected_inspected
                    )

                    all_match = (
                        accepted_match
                        and skipped_match
                        and inspected_match
                    )

                    id_accepted_match = (
                        id_accepted == expected_accepted
                    )

                    id_skipped_match = (
                        id_skipped == expected_skipped
                    )

                    id_all_match = (
                        id_accepted_match
                        and id_skipped_match
                    )

                    expected_reasons = Counter(
                        s["reason"]
                        for s in expected_skipped
                    )

                    actual_reasons = Counter(
                        s["reason"]
                        for s in skipped
                    )

                    accepted_texts = [
                        texts[(domain, docid)]
                        for docid in expected_accepted
                    ]

                    record = {
                        "dataset": "bright",
                        "domain": domain,
                        "model": "Qwen3.6",
                        "seed": 0,
                        "query_id": qid,
                        "round": r,
                        "expected_accepted": len(
                            expected_accepted
                        ),
                        "reconstructed_accepted": len(
                            accepted
                        ),
                        "expected_skipped": len(
                            expected_skipped
                        ),
                        "reconstructed_skipped": len(
                            skipped
                        ),
                        "expected_inspected": (
                            expected_inspected
                        ),
                        "reconstructed_inspected": inspected,
                        "accepted_match": accepted_match,
                        "skipped_match": skipped_match,
                        "inspected_match": inspected_match,
                        "reason_counts_match": (
                            expected_reasons
                            == actual_reasons
                        ),
                        "all_match": all_match,
                        "id_accepted_match": (
                            id_accepted_match
                        ),
                        "id_skipped_match": id_skipped_match,
                        "id_all_match": id_all_match,
                        "text_blacklist_size": len(
                            text_blacklist
                        ),
                        "id_blacklist_size": len(
                            id_blacklist
                        ),
                        "unique_feedback_ids": len(
                            set(expected_accepted)
                        ),
                        "unique_feedback_texts": len(
                            set(accepted_texts)
                        ),
                        "within_feedback_duplicate_texts": (
                            len(accepted_texts)
                            - len(set(accepted_texts))
                        ),
                    }

                    records.append(record)
                    domain_records.append(record)

                    if not all_match:
                        mismatches.append({
                            "domain": domain,
                            "query_id": qid,
                            "round": r,
                            "expected_accepted": (
                                expected_accepted
                            ),
                            "reconstructed_accepted": (
                                accepted
                            ),
                            "expected_skipped": (
                                expected_skipped
                            ),
                            "reconstructed_skipped": skipped,
                        })

        assert len(query_ids) == expected_queries

        expected_events = expected_queries * 3

        assert len(domain_records) == expected_events

        text_matches = sum(
            row["all_match"]
            for row in domain_records
        )

        id_matches = sum(
            row["id_all_match"]
            for row in domain_records
        )

        print(
            domain,
            "text matches:",
            f"{text_matches}/{expected_events}",
            "ID matches:",
            f"{id_matches}/{expected_events}",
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

    match_columns = [
        "accepted_match",
        "skipped_match",
        "inspected_match",
        "reason_counts_match",
        "all_match",
        "id_accepted_match",
        "id_skipped_match",
        "id_all_match",
    ]

    def summarize(group):
        row = {
            "observations": len(group)
        }

        for col in match_columns:
            row[col + "_count"] = int(
                group[col].sum()
            )

            row[col + "_rate"] = float(
                group[col].mean()
            )

        row["feedback_with_duplicate_texts"] = int(
            group[
                "within_feedback_duplicate_texts"
            ].gt(0).sum()
        )

        row["mean_unique_feedback_texts"] = float(
            group["unique_feedback_texts"].mean()
        )

        return row

    summary_rows = []

    for (domain, r), group in results.groupby(
        ["domain", "round"]
    ):
        summary_rows.append({
            "domain": domain,
            "round": r,
            **summarize(group),
        })

    for r, group in results.groupby("round"):
        summary_rows.append({
            "domain": "all",
            "round": r,
            **summarize(group),
        })

    summary_rows.append({
        "domain": "all",
        "round": "all",
        **summarize(results),
    })

    summary = pd.DataFrame(summary_rows)

    OUT.mkdir(parents=True, exist_ok=False)

    results.to_csv(
        OUT / "validation_per_query.csv",
        index=False
    )

    summary.to_csv(
        OUT / "validation_summary.csv",
        index=False
    )

    with open(
        OUT / "validation_mismatches.json", "w"
    ) as f:
        json.dump(mismatches, f, indent=2)

    metadata = {
        "dataset": "bright",
        "model": "Qwen3.6",
        "seed": 0,
        "queries": 749,
        "feedback_rounds": [1, 2, 3],
        "context_k": K,
        "candidate_depth": 100,
        "filtering_unit": "exact_passage_text",
        "comparison_baseline": "document_id",
        "blacklist_scope": "per_query_persistent",
        "history": "raw_top_k_two_rounds_ago",
        "within_round_deduplication": False,
        "text_preprocessing": "none",
        "source_commit": (
            "c0c5df7694bc436d95e645708d13bdb18594ad6c"
        ),
        "corpus_revision": extraction_config[
            "corpus_revision"
        ],
        "observations": len(results),
        "exact_text_matches": int(
            results["all_match"].sum()
        ),
        "document_id_matches": int(
            results["id_all_match"].sum()
        ),
        "exact_text_mismatches": len(mismatches),
        "filtering_decisions_equivalent": (
            len(mismatches) == 0
        ),
        "original_corpus_equivalence_verified": False,
    }

    with open(OUT / "config.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print()
    print("Queries:", 749)
    print("Feedback events:", len(results))
    print(
        "Exact-text matches:",
        int(results["all_match"].sum())
    )
    print(
        "Document-ID matches:",
        int(results["id_all_match"].sum())
    )
    print("Exact-text mismatches:", len(mismatches))
    print(
        "Feedback events with duplicate texts:",
        int(
            results[
                "within_feedback_duplicate_texts"
            ].gt(0).sum()
        )
    )
    print("Saved to:", OUT)

    if mismatches:
        raise RuntimeError(
            "Filtering reconstruction mismatches detected. "
            "Inspect validation_mismatches.json."
        )

    print("All exact-text filtering checks passed")


if __name__ == "__main__":
    main()
