"""ThinkQE vs BM25: 5 models x 9 datasets = 45 paired sign-flip tests, Holm-corrected (CPU, a few minutes).

Per query: nDCG@10 of the final ThinkQE ranking (aug3) averaged over seeds, vs BM25 (aug0).
Run from the repo root:  python snellius/sig45.py
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from term_pilot import BRIGHT, DL, ndcg10, read_qrels, read_run, sign_flip_p  # noqa: E402

OUT = [os.path.expanduser("~/thinkqe_results/outputs"), "/scratch-shared/scur0900/thinkqe/outputs"]
# folder = <dataset>_<model><suffix>batched_s<seed>; Phi-4 runs use the thinksplit parsing fix
MODELS = {"R1-14B": "DeepSeek-R1-Distill-Qwen-14B__", "Qwen3-8B": "Qwen3-8B__", "Qwen3-14B": "Qwen3-14B__",
          "OpenThinker2-7B": "OpenThinker2-7B__", "Phi-4-reasoning": "Phi-4-reasoning__thinksplit_"}


def folders(d, m):
    found = {}
    for base in OUT:
        for f in glob.glob(os.path.join(base, f"{d}_*{m}batched_s[0-9]")):
            if os.path.basename(f).split("_s")[-1] not in found and \
                    os.path.exists(os.path.join(f, "bm25-aug3_result_retrieval.trec")):
                found[os.path.basename(f).split("_s")[-1]] = f
    return [found[s] for s in sorted(found)]


def main():
    only = sys.argv[1:]   # optional: model names to run, e.g. Phi-4-reasoning
    tests = []
    for d in list(DL) + BRIGHT:
        qrels = read_qrels(d, "bright/data")
        for name, m in MODELS.items():
            if only and name not in only:
                continue
            fs = folders(d, m)
            if not fs:
                print(f"  MISSING {d} {name}")
                continue
            bm = read_run(os.path.join(fs[0], "bm25-aug0_result_retrieval.trec"))
            runs = [read_run(os.path.join(f, "bm25-aug3_result_retrieval.trec")) for f in fs]
            diffs, a, b = [], [], []
            for q, rel in qrels.items():
                if not any(g > 0 for g in rel.values()):
                    continue
                x = sum(ndcg10([doc for doc, _ in r.get(q, [])], rel) for r in runs) / len(runs)
                y = ndcg10([doc for doc, _ in bm.get(q, [])], rel)
                diffs.append(x - y); a.append(x); b.append(y)
            tests.append((d, name, len(fs), len(diffs), 100 * sum(b) / len(b), 100 * sum(a) / len(a),
                          sign_flip_p(diffs)))
            print(f"  {d} {name}: {len(fs)} seeds, {len(diffs)} queries", flush=True)
    order = sorted(range(len(tests)), key=lambda i: tests[i][6])
    adj, run = [0.0] * len(tests), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(tests) - rank) * tests[i][6]))
        adj[i] = run
    print(f"\n{'dataset':20s} {'model':16s} seeds   n   BM25  ThinkQE      p      p_holm")
    for t, ph in zip(tests, adj):
        print(f"{t[0]:20s} {t[1]:16s} {t[2]:5d} {t[3]:4d} {t[4]:6.1f} {t[5]:8.1f} {t[6]:8.5f} {ph:8.5f}"
              + ("" if ph < .05 else "   <-- NOT significant"))
    print(f"\n{len(tests)} tests, {sum(p < .05 for p in adj)} significant after Holm (alpha .05)")


if __name__ == "__main__":
    main()
