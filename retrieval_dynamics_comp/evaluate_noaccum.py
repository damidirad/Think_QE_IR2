import importlib.util
import json
from pathlib import Path

import pandas as pd

ROOT = Path.home() / "thinkqe_analysis"

RUN = (
    Path.home() / "thinkqe_local/outputs"
    / "dl19_Qwen3.6__noaccum_batched_s0"
)

OUT = ROOT / "retrieval_dynamics_comp/api_noaccum/dl19"

DIFFICULTY = (
    ROOT / "analysis/query_difficulty_analysis"
    / "api_noaccum/dl19/data"
)

QRELS = (
    Path.home() / ".cache/anserini/topics-and-qrels"
    / "qrels.dl19-passage.txt"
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

assert len(qrels) == 9260
assert len(qids) == 43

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
            "dataset": "dl19",
            "domain": "dl19",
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
DIFFICULTY.mkdir(parents=True, exist_ok=True)

df.to_csv(OUT / "all_query_metrics.csv", index=False)
df.to_csv(DIFFICULTY / "all_query_metrics.csv", index=False)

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
    DIFFICULTY / "per_query_scores.csv",
    index=False
)

print("Queries:", len(wide))
print("Observations:", len(df))
print("Completed rounds:", sorted(df["round"].unique()))
print("Saved:", OUT)
print("Saved:", DIFFICULTY)
