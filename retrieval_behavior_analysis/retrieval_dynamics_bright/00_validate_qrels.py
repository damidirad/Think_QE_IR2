import csv
import re
import subprocess
from pathlib import Path

REPO = Path("/home/scur0915/project/Think_QE_IR2")
QRELS = REPO / "bright/data/pyserini_qrels"
RUNS = Path("/scratch-shared/scur0920/thinkqe/outputs")
OUTPUT = Path("/scratch-shared/scur0915/retrieval_analysis_bright")

JAR = Path.home() / (
    ".cache/pyserini/eval/"
    "jtreceval-0.0.5-jar-with-dependencies.jar"
)

DOMAINS = {
    "biology": 103,
    "earth_science": 116,
    "economics": 103,
    "psychology": 101,
    "robotics": 101,
    "stackoverflow": 117,
    "sustainable_living": 108,
}

METRICS = {
    "ndcg@10": "ndcg_cut_10",
    "recall@5": "recall_5",
    "recall@10": "recall_10",
    "recall@100": "recall_100",
}

TOLERANCE = 0.00005

OUTPUT.mkdir(parents=True, exist_ok=True)

if not JAR.is_file():
    raise FileNotFoundError(JAR)

results = []

for domain, expected_queries in DOMAINS.items():
    print(f"\nDomain: {domain}", flush=True)

    qrels_file = QRELS / f"{domain}.tsv"
    run_dir = RUNS / f"{domain}_Qwen3.6__batched_s0"

    gold = {}

    with qrels_file.open() as f:
        for line in f:
            qid, _, docid, rel = line.rstrip("\n").split("\t")

            if int(rel) != 1:
                raise ValueError(f"Unexpected relevance: {line}")

            docs = gold.setdefault(qid, set())

            if docid in docs:
                raise ValueError(f"Duplicate judgment: {line}")

            docs.add(docid)

    if len(gold) != expected_queries:
        raise ValueError(
            f"{domain}: expected {expected_queries} queries, "
            f"found {len(gold)}"
        )

    print(f"Queries: {len(gold)}")
    print(f"Gold judgments: {sum(map(len, gold.values()))}")

    reference = {}

    with (run_dir / "metrics_per_round.txt").open() as f:
        for line in f:
            match = re.match(r"round\s+(\d+):", line)

            if match:
                round_id = int(match.group(1))

                for metric, value in re.findall(
                    r"(ndcg@10|recall@5|recall@10|recall@100)"
                    r"=([0-9.]+)",
                    line,
                ):
                    reference[(round_id, metric)] = float(value)

    for round_id in range(4):
        run_file = (
            run_dir /
            f"bm25-aug{round_id}_result_retrieval.trec"
        )

        retrieved_queries = set()

        with run_file.open() as f:
            for line in f:
                fields = line.split()

                if len(fields) != 6:
                    raise ValueError(f"Invalid TREC row: {line}")

                retrieved_queries.add(fields[0])

        if retrieved_queries != set(gold):
            raise ValueError(
                f"{domain} R{round_id}: query ID mismatch"
            )

        command = [
            "java", "-jar", str(JAR),
            "-c",
            "-m", "ndcg_cut.10",
            "-m", "recall.5,10,100",
            str(qrels_file),
            str(run_file),
        ]

        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
        )

        computed = {}

        for line in process.stdout.splitlines():
            fields = line.split()

            if len(fields) == 3 and fields[1] == "all":
                computed[fields[0]] = float(fields[2])

        for metric, trec_name in METRICS.items():
            original = reference.get((round_id, metric))
            actual = computed.get(trec_name)

            if original is None or actual is None:
                raise ValueError(
                    f"Missing metric: {domain} R{round_id} {metric}"
                )

            difference = abs(original - actual)
            passed = difference <= TOLERANCE

            results.append({
                "domain": domain,
                "round": round_id,
                "metric": metric,
                "original": original,
                "recomputed": actual,
                "absolute_difference": difference,
                "passed": passed,
            })

            status = "PASS" if passed else "FAIL"

            print(
                f"R{round_id} {metric}: "
                f"original={original:.4f} "
                f"recomputed={actual:.4f} "
                f"{status}",
                flush=True,
            )

output_file = OUTPUT / "qrels_validation.csv"

with output_file.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

passed = sum(row["passed"] for row in results)

print(f"\nPassed: {passed}/{len(results)}")
print(f"Failed: {len(results) - passed}")
print(f"Saved: {output_file}")

if passed != len(results):
    raise SystemExit(1)
