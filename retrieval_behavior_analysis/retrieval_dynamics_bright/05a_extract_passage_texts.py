import json
import hashlib
from pathlib import Path
from collections import Counter

import pandas as pd
import pyarrow.parquet as pq

BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

EXP = BASE / "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

CORPUS = BASE / "corpus" / "documents"

RUNS = Path("/scratch-shared/scur0920/thinkqe/outputs")

OUT = EXP / "passage_texts"

REVISION = "8c3fa985016abc6b0e914d82dd01950e0669c0b7"

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}


def main():
    if OUT.exists():
        raise FileExistsError(OUT)

    summaries = []
    records = []
    total_queries = 0

    for domain, expected_queries in DOMAINS.items():

        run = RUNS / f"{domain}_Qwen3.6__batched_s0"

        with open(run / "run_config.json") as f:
            config = json.load(f)

        args = config.get("args", config)

        assert args["answer_key"] == "contents"
        assert args["keep_passage_num"] == 5
        assert args["use_passage_filter"] is True

        required = set()
        query_ids = set()
        max_inspected = 0
        occurrences = 0

        with open(run / "trajectory.jsonl") as f:
            for line in f:
                q = json.loads(line)

                qid = str(q["query_id"])

                if qid in query_ids:
                    raise ValueError(
                        f"Duplicate query: {domain}, {qid}"
                    )

                query_ids.add(qid)

                rounds = {
                    r["round"]: r for r in q["rounds"]
                }

                assert len(q["rounds"]) == 4
                assert set(rounds) == {0, 1, 2, 3}

                for r in [0, 1, 2]:

                    candidates = rounds[r]["top_docids"]

                    assert len(candidates) == 100
                    assert len(set(candidates)) == 100

                    required.update(candidates)
                    occurrences += len(candidates)

                    feedback = rounds[r + 1]

                    accepted = feedback["llm_input_docids"]
                    skipped = feedback["skipped_by_filter"]

                    assert len(accepted) == 5

                    inspected = len(accepted) + len(skipped)

                    assert inspected <= len(candidates)

                    max_inspected = max(
                        max_inspected, inspected
                    )

                    assert set(accepted).issubset(
                        candidates[:inspected]
                    )

                    for s in skipped:
                        rank = s["rank"]

                        assert 1 <= rank <= inspected
                        assert candidates[rank - 1] == s["docid"]

        assert len(query_ids) == expected_queries

        total_queries += len(query_ids)

        path = CORPUS / f"{domain}-00000-of-00001.parquet"

        parquet = pq.ParquetFile(path)

        texts = {}
        seen_ids = set()
        duplicate_ids = 0
        conflicting_required_ids = 0

        for batch in parquet.iter_batches(
            batch_size=2048,
            columns=["id", "content"]
        ):
            for doc in batch.to_pylist():

                docid = doc["id"].replace(" ", "_")

                content = doc["content"]

                if not isinstance(content, str):
                    raise ValueError(
                        f"Invalid passage text: {domain}, {docid}"
                    )

                if docid in seen_ids:
                    duplicate_ids += 1

                    if (
                        docid in texts
                        and texts[docid] != content
                    ):
                        conflicting_required_ids += 1

                    continue

                seen_ids.add(docid)

                if docid in required:
                    texts[docid] = content

        missing = required - set(texts)

        if missing:
            raise ValueError(
                f"{domain}: {len(missing)} missing passages. "
                f"Examples: {sorted(missing)[:10]}"
            )

        text_counts = Counter(texts.values())

        duplicate_groups = sum(
            count > 1 for count in text_counts.values()
        )

        ids_in_duplicate_groups = sum(
            count for count in text_counts.values()
            if count > 1
        )

        for docid in sorted(texts):

            text = texts[docid]

            records.append({
                "domain": domain,
                "doc_id": docid,
                "passage_text": text,
                "text_sha256": hashlib.sha256(
                    text.encode("utf-8")
                ).hexdigest(),
                "text_characters": len(text),
                "identical_text_id_count": text_counts[text],
            })

        summaries.append({
            "domain": domain,
            "queries": len(query_ids),
            "corpus_rows": parquet.metadata.num_rows,
            "unique_corpus_ids": len(seen_ids),
            "duplicate_normalized_ids": duplicate_ids,
            "conflicting_required_ids": conflicting_required_ids,
            "candidate_occurrences": occurrences,
            "required_documents": len(required),
            "matched_documents": len(texts),
            "missing_documents": len(missing),
            "unique_passage_texts": len(text_counts),
            "duplicate_text_groups": duplicate_groups,
            "ids_in_duplicate_text_groups": ids_in_duplicate_groups,
            "redundant_ids": len(texts) - len(text_counts),
            "redundant_id_fraction": (
                1 - len(text_counts) / len(texts)
            ),
            "max_inspected_rank": max_inspected,
        })

        print(
            domain,
            "required:", len(required),
            "matched:", len(texts),
            "unique texts:", len(text_counts),
            "duplicate text groups:", duplicate_groups,
            "max inspected:", max_inspected,
            flush=True
        )

    assert total_queries == 749

    df = pd.DataFrame(records)
    summary = pd.DataFrame(summaries)

    assert not df.duplicated(
        ["domain", "doc_id"]
    ).any()

    assert summary["candidate_occurrences"].sum() == 224700
    assert summary["missing_documents"].sum() == 0
    assert len(df) == summary["matched_documents"].sum()

    OUT.mkdir(parents=True, exist_ok=False)

    df.to_parquet(
        OUT / "candidate_passage_texts.parquet",
        index=False
    )

    summary.to_csv(
        OUT / "passage_extraction_summary.csv",
        index=False
    )

    metadata = {
        "dataset": "bright",
        "retrieval_model": "Qwen3.6",
        "seed": 0,
        "corpus_repository": "xlangai/BRIGHT",
        "corpus_revision": REVISION,
        "corpus_configuration": "documents",
        "corpus_directory": str(CORPUS),
        "runs_directory": str(RUNS),
        "source_commit": (
            "c0c5df7694bc436d95e645708d13bdb18594ad6c"
        ),
        "answer_key": "contents",
        "retrieval_rounds": [0, 1, 2],
        "feedback_rounds": [1, 2, 3],
        "candidate_depth": 100,
        "context_k": 5,
        "document_identity": ["domain", "doc_id"],
        "document_id_normalization": (
            "replace spaces with underscores"
        ),
        "duplicate_id_policy": "keep first occurrence",
        "text_preprocessing": "none",
        "text_comparison": "exact string equality",
        "queries": total_queries,
        "required_documents": int(
            summary["required_documents"].sum()
        ),
        "matched_documents": len(df),
        "missing_documents": 0,
        "original_corpus_equivalence_verified": False,
    }

    with open(OUT / "config.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print()
    print("Total queries:", total_queries)
    print("Candidate occurrences:", 224700)
    print("Unique document keys:", len(df))
    print(
        "Unique domain-scoped passage texts:",
        summary["unique_passage_texts"].sum()
    )
    print(
        "Redundant document IDs:",
        summary["redundant_ids"].sum()
    )
    print("Missing documents: 0")
    print("Saved to:", OUT)


if __name__ == "__main__":
    main()
