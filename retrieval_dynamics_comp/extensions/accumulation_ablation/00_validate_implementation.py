import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--run-dir", type=Path, required=True)
args = parser.parse_args()

config = json.loads(
    (args.run_dir / "run_config.json").read_text()
)["args"]

assert config["accumulate"] is False
assert config["use_passage_filter"] is True

weight = config["reqeat_weight"]
assert weight > 0

records = [
    json.loads(line)
    for line in (args.run_dir / "trajectory.jsonl").read_text().splitlines()
    if line.strip()
]

checked = 0
failures = []

for record in records:
    query = record["query"]

    for r in record["rounds"]:
        if r["round"] == 0:
            continue

        expansions = r["expansions"]

        repeat = max(
            int(
                len("\n".join(expansions).split())
                / (len(query.split()) * weight)
            ),
            1
        )

        expected = "\n".join(
            [query] * repeat + expansions
        ).lower()

        checked += 1

        if expected != r["bm25_query"]:
            failures.append({
                "query_id": record["query_id"],
                "round": r["round"]
            })

print("Queries:", len(records))
print("Expanded queries checked:", checked)
print("Exact matches:", checked - len(failures))
print("Mismatches:", len(failures))

if failures:
    print(failures)

assert not failures, "Query reconstruction mismatch"

print("Non-accumulation query reconstruction passed.")
