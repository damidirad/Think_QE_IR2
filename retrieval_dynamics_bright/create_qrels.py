import csv
from pathlib import Path

QRELS = Path.home() / "project/Think_QE_IR2/bright/data/pyserini_qrels"
BASE = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

DOMAINS = {
    "biology": (103, 391),
    "earth_science": (116, 588),
    "economics": (103, 800),
    "psychology": (101, 692),
    "robotics": (101, 521),
    "stackoverflow": (117, 569),
    "sustainable_living": (108, 576),
}

BASE.mkdir(parents=True, exist_ok=True)

rows = []
queries = set()
documents = set()
seen = set()

for domain, (expected_queries, expected_judgments) in DOMAINS.items():
    domain_queries = set()
    domain_documents = set()
    count = 0

    with (QRELS / f"{domain}.tsv").open() as f:
        for line in f:
            qid, unused, docid, rel = line.rstrip("\n").split("\t")

            if int(rel) != 1:
                raise ValueError(f"Invalid relevance: {line}")

            key = (domain, qid, docid)

            if key in seen:
                raise ValueError(f"Duplicate judgment: {key}")

            seen.add(key)
            queries.add((domain, qid))
            documents.add((domain, docid))
            domain_queries.add(qid)
            domain_documents.add(docid)

            rows.append({
                "query_id": qid,
                "unused": unused,
                "doc_id": docid,
                "relevance": int(rel),
                "dataset": "bright",
                "domain": domain,
            })

            count += 1

    if len(domain_queries) != expected_queries:
        raise ValueError(f"{domain}: query count mismatch")

    if count != expected_judgments:
        raise ValueError(f"{domain}: judgment count mismatch")

    print(
        f"{domain}: {len(domain_queries)} queries, "
        f"{count} judgments, "
        f"{len(domain_documents)} unique gold documents"
    )

if len(queries) != 749 or len(rows) != 4137:
    raise ValueError("Total count mismatch")

output = BASE / "ground_truth_qrels.csv"

with output.open("x", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\nTotal queries: {len(queries)}")
print(f"Total judgments: {len(rows)}")
print(f"Unique gold documents: {len(documents)}")
print(f"Saved: {output}")