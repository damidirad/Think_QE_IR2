import argparse
import importlib.util
import json
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--dataset", choices=["dl19", "dl20"], default="dl19")
args = parser.parse_args()

DATASET = args.dataset
EXPECTED_QUERIES = {"dl19": 43, "dl20": 54}[DATASET]
EXPECTED_JUDGMENTS = {"dl19": 9260, "dl20": 11386}[DATASET]

ROOT = Path(__file__).resolve().parents[1]

RUN = (
    Path.home() / "thinkqe_local/outputs"
    / f"{DATASET}_Qwen3.6__noaccum_batched_s0"
)

OUT = ROOT / f"retrieval_dynamics_comp/extensions/accumulation_ablation/data/{DATASET}"


QRELS = (
    Path.home() / ".cache/anserini/topics-and-qrels"
    / f"qrels.{DATASET}-passage.txt"
)

spec = importlib.util.spec_from_file_location(
    "official_ndcg",
    ROOT / "retrieval_dynamics_comp/07b_official_ndcg.py"
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

qrels = pd.read_csv(
    QRELS,
    sep=r"\s+",
    names=["query_id", "unused", "doc_id", "relevance"],
    dtype={"query_id": str, "doc_id": str}
)

qids = set(qrels.query_id)

assert len(qrels) == EXPECTED_JUDGMENTS
assert len(qids) == EXPECTED_QUERIES

rows = []

for r in range(4):
    run_file = RUN / f"bm25-aug{r}_result_retrieval.trec"
    metrics_file = Path(str(run_file) + ".metrics.json")

    if not run_file.exists() or not metrics_file.exists():
        break

    scores, aggregate = module.evaluate(
        QRELS, run_file, qids
    )

    reference = json.loads(metrics_file.read_text())
    reference_ndcg = reference["ndcg@10"] / 100

    assert abs(
        aggregate["ndcg_cut_10"] - reference_ndcg
    ) <= 0.00005001

    for qid in sorted(qids):
        rows.append({
            "dataset": DATASET,
            "domain": DATASET,
            "model": "Qwen3.6",
            "seed": 0,
            "query_id": qid,
            "round": r,
            "ndcg_at_5": scores[(qid, "ndcg_cut_5")],
            "ndcg_at_10": scores[(qid, "ndcg_cut_10")]
        })

    print(f"R{r}: {aggregate['ndcg_cut_10'] * 100:.2f}")

df = pd.DataFrame(rows)

assert not df.empty
assert not df.duplicated(["query_id", "round"]).any()

OUT.mkdir(parents=True, exist_ok=True)

df.to_csv(OUT / "all_query_metrics.csv", index=False)

wide = df.pivot(
    index=["dataset", "domain", "query_id"],
    columns="round",
    values="ndcg_at_10"
).reset_index()

wide.columns.name = None

wide = wide.rename(columns={
    r: f"ndcg_r{r}" for r in range(4)
})

wide.to_csv(
    OUT / "per_query_scores.csv",
    index=False
)

print("Queries:", len(wide))
print("Observations:", len(df))
print("Completed rounds:", sorted(df["round"].unique()))
print("Saved:", OUT)
