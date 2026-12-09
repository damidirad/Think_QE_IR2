import csv
import json
import math
from collections import defaultdict
from pathlib import Path

BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")
RUNS = Path("/scratch-shared/scur0920/thinkqe/outputs")

MODEL = "Qwen3.6"
SEED = 0
ROUNDS = [0, 1, 2, 3]
K = 5
COLLECT_K = 10

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}

OUTPUT = BASE / "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"

if OUTPUT.exists() and any(OUTPUT.iterdir()):
    raise FileExistsError(f"Output directory is not empty: {OUTPUT}")

gold = defaultdict(set)

with (BASE / "ground_truth_qrels.csv").open() as f:
    for row in csv.DictReader(f):
        if int(row["relevance"]) >= 1:
            gold[(row["domain"], row["query_id"])].add(
                row["doc_id"]
            )

gold_documents = {
    (domain, docid)
    for (domain, qid), docs in gold.items()
    for docid in docs
}

if len(gold) != 749:
    raise ValueError("Unexpected number of gold queries")

if len(gold_documents) != 4105:
    raise ValueError("Unexpected number of gold documents")

rows = []
retrieved_top5 = set()
retrieved_top10 = set()
summary = []

for domain, expected_queries in DOMAINS.items():

    print(f"\nDomain: {domain}", flush=True)

    run_dir = RUNS / f"{domain}_{MODEL}__batched_s{SEED}"

    expected_qids = {
        qid for d, qid in gold if d == domain
    }

    if len(expected_qids) != expected_queries:
        raise ValueError(f"{domain}: gold query count mismatch")

    domain_top5 = set()
    domain_top10 = set()

    for round_id in ROUNDS:

        run_file = (
            run_dir /
            f"bm25-aug{round_id}_result_retrieval.trec"
        )

        rankings = defaultdict(list)
        seen_docs = defaultdict(set)
        seen_ranks = defaultdict(set)

        with run_file.open() as f:
            for line_number, line in enumerate(f, 1):

                fields = line.split()

                if len(fields) != 6:
                    raise ValueError(
                        f"{run_file}:{line_number}: invalid TREC row"
                    )

                qid, _, docid, rank, score, _ = fields

                rank = int(rank)
                score = float(score)

                if rank < 1 or not math.isfinite(score):
                    raise ValueError(
                        f"{domain} R{round_id}: invalid rank or score"
                    )

                if docid in seen_docs[qid]:
                    raise ValueError(
                        f"{domain} R{round_id} Q{qid}: "
                        f"duplicate document {docid}"
                    )

                if rank in seen_ranks[qid]:
                    raise ValueError(
                        f"{domain} R{round_id} Q{qid}: "
                        f"duplicate rank {rank}"
                    )

                seen_docs[qid].add(docid)
                seen_ranks[qid].add(rank)

                rankings[qid].append((rank, docid, score))

        if set(rankings) != expected_qids:
            raise ValueError(
                f"{domain} R{round_id}: query ID mismatch"
            )

        depths = []
        round_top5 = set()
        round_top10 = set()

        for qid, ranking in rankings.items():

            ranking.sort(key=lambda x: x[0])

            ranks = [item[0] for item in ranking]

            if ranks != list(range(1, len(ranking) + 1)):
                raise ValueError(
                    f"{domain} R{round_id} Q{qid}: nonconsecutive ranks"
                )

            if len(ranking) < COLLECT_K:
                raise ValueError(
                    f"{domain} R{round_id} Q{qid}: "
                    f"fewer than {COLLECT_K} documents"
                )

            depths.append(len(ranking))

            for rank, docid, score in ranking[:COLLECT_K]:

                key = (domain, docid)

                retrieved_top10.add(key)
                domain_top10.add(key)
                round_top10.add(key)

                if rank <= K:
                    retrieved_top5.add(key)
                    domain_top5.add(key)
                    round_top5.add(key)

                rows.append({
                    "dataset": "bright",
                    "domain": domain,
                    "model": MODEL,
                    "seed": SEED,
                    "query_id": qid,
                    "round": round_id,
                    "rank": rank,
                    "doc_id": docid,
                    "score": score,
                    "is_gold": int(
                        docid in gold[(domain, qid)]
                    ),
                })

        summary.append({
            "domain": domain,
            "round": round_id,
            "queries": len(rankings),
            "min_depth": min(depths),
            "max_depth": max(depths),
            "mean_depth": sum(depths) / len(depths),
            "unique_top5": len(round_top5),
            "unique_top10": len(round_top10),
        })

        print(
            f"R{round_id}: {len(rankings)} queries, "
            f"depth={min(depths)}-{max(depths)}, "
            f"unique top5={len(round_top5)}, "
            f"unique top10={len(round_top10)}",
            flush=True,
        )

    print(f"Domain unique top5: {len(domain_top5)}")
    print(f"Domain unique top10: {len(domain_top10)}")

expected_rows = sum(DOMAINS.values()) * len(ROUNDS) * COLLECT_K

if len(rows) != expected_rows:
    raise ValueError(
        f"Expected {expected_rows} rows, found {len(rows)}"
    )

top5_rows = [row for row in rows if row["rank"] <= K]

if len(top5_rows) != 14980:
    raise ValueError("Unexpected top5 row count")

required_documents = gold_documents | retrieved_top10

OUTPUT.mkdir(parents=True, exist_ok=True)

def write_csv(filename, records):
    with (OUTPUT / filename).open("x", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=records[0].keys(),
        )
        writer.writeheader()
        writer.writerows(records)

write_csv("retrieved_documents.csv", top5_rows)
write_csv("retrieved_documents_top10.csv", rows)
write_csv("collection_summary.csv", summary)

document_rows = [
    {
        "domain": domain,
        "doc_id": docid,
        "is_gold_document": int(
            (domain, docid) in gold_documents
        ),
        "retrieved_top5": int(
            (domain, docid) in retrieved_top5
        ),
        "retrieved_top10": int(
            (domain, docid) in retrieved_top10
        ),
    }
    for domain, docid in sorted(required_documents)
]

write_csv("required_embedding_docids.csv", document_rows)

config = {
    "dataset": "bright",
    "model": MODEL,
    "seed": SEED,
    "rounds": ROUNDS,
    "context_k": K,
    "collection_k": COLLECT_K,
    "relevance_threshold": 1,
    "domains": DOMAINS,
    "runs_dir": str(RUNS),
    "qrels_file": str(BASE / "ground_truth_qrels.csv"),
    "ranking_order": "recorded_trec_rank",
    "query_identity": ["domain", "query_id"],
    "document_identity": ["domain", "doc_id"],
    "top5_occurrences": len(top5_rows),
    "top10_occurrences": len(rows),
    "unique_top5_documents": len(retrieved_top5),
    "unique_top10_documents": len(retrieved_top10),
    "unique_gold_documents": len(gold_documents),
    "required_embeddings": len(required_documents),
}

with (OUTPUT / "config.json").open("x") as f:
    json.dump(config, f, indent=2)

print(f"\nTotal queries: {sum(DOMAINS.values())}")
print(f"Total rankings: {sum(DOMAINS.values()) * len(ROUNDS)}")
print(f"Top5 occurrences: {len(top5_rows)}")
print(f"Top10 occurrences: {len(rows)}")
print(f"Unique top5 documents: {len(retrieved_top5)}")
print(f"Unique top10 documents: {len(retrieved_top10)}")
print(f"Unique gold documents: {len(gold_documents)}")
print(f"Required embeddings: {len(required_documents)}")
print(f"Saved: {OUTPUT}")
