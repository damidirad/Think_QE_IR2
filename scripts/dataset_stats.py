"""Dataset statistics for Section 3.2, computed from the files we actually evaluate with.

Queries come from a reference run's R0 topics file (the exact text ThinkQE received), qrels from the
same sources as the evaluation, corpus sizes from the Lucene indexes. Only queries with at least one
positive judgment are counted, matching the evaluation.

Run from the repo root (CPU only, it reads index metadata):
    python scripts/dataset_stats.py
"""
import argparse
import json
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evalutils import BRIGHT, DL, read_qrels  # noqa: E402

NAMES = {"dl19": "TREC DL19", "dl20": "TREC DL20", "biology": "Biology", "earth_science": "Earth science",
         "economics": "Economics", "psychology": "Psychology", "robotics": "Robotics",
         "stackoverflow": "Stack Overflow", "sustainable_living": "Sustainable living"}
MSMARCO_DOCS = 8_841_823  # fallback if the prebuilt index cannot be opened


def corpus_size(d, bright_dir):
    try:
        from pyserini.index.lucene import IndexReader
        r = (IndexReader.from_prebuilt_index("msmarco-v1-passage") if d in DL
             else IndexReader(os.path.join(bright_dir, "pyserini_indexes", d)))
        return r.stats()["documents"]
    except Exception as e:  # noqa: BLE001
        print(f"  [{d}] could not open index ({e.__class__.__name__}); ", end="", file=sys.stderr)
        if d in DL:
            print("using the known MS MARCO size", file=sys.stderr)
            return MSMARCO_DOCS
        print("leaving corpus size empty", file=sys.stderr)
        return None


def topics(d, out_dir, run):
    path = os.path.join(out_dir, run.format(d=d), "bm25-aug0_result_retrieval.trec.topics.jsonl")
    with open(path) as f:
        return {str(q): t for q, t in (json.loads(line) for line in f)}


def stats(d, args):
    qrels = read_qrels(d, args.bright_dir)
    q = topics(d, args.out_dir, args.run)
    ids = [i for i in q if i in qrels and any(g > 0 for g in qrels[i].values())]
    words = [len(q[i].split()) for i in ids]  # whitespace words, as in Eq. 1
    rel = [sum(g >= 1 for g in qrels[i].values()) for i in ids]
    rel2 = [sum(g >= 2 for g in qrels[i].values()) for i in ids]
    judged = [len(qrels[i]) for i in ids]
    return dict(name=NAMES[d], n=len(ids), docs=corpus_size(d, args.bright_dir),
                qlen=st.mean(words), qlen_med=st.median(words),
                rel=st.mean(rel), rel2=st.mean(rel2) if d in DL else None, judged=st.mean(judged),
                graded=d in DL)


def fmt_docs(n):
    if n is None:
        return "--"
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n:,}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default=os.environ.get("THINKQE_OUT", "outputs"))
    ap.add_argument("--run", default="{d}_DeepSeek-R1-Distill-Qwen-14B__batched_s0",
                    help="run folder template with {d}; only its R0 topics file is read")
    ap.add_argument("--bright_dir", default="bright/data")
    args = ap.parse_args()

    rows = []
    for d in list(DL) + BRIGHT:
        try:
            rows.append(stats(d, args))
        except FileNotFoundError as e:
            print(f"  [{d}] skipped: {e}", file=sys.stderr)

    print(f"\n{'Dataset':20s} {'Queries':>7s} {'Docs':>10s} {'Q words':>8s} {'(median)':>8s} "
          f"{'Rel/q':>6s} {'Rel>=2/q':>8s} {'Judged/q':>8s}")
    for r in rows:
        rel2 = f"{r['rel2']:.1f}" if r["rel2"] is not None else "--"
        print(f"{r['name']:20s} {r['n']:7d} {fmt_docs(r['docs']):>10s} {r['qlen']:8.1f} {r['qlen_med']:8.0f} "
              f"{r['rel']:6.1f} {rel2:>8s} {r['judged']:8.1f}")
    b = [r for r in rows if not r["graded"]]
    if b:
        print(f"{'BRIGHT total':20s} {sum(r['n'] for r in b):7d}")

    print("\n% ---- LaTeX ----")
    print(r"""\begin{table}[t]
\centering
\caption{Dataset statistics. Queries are those with at least one relevant document. Query length is in
whitespace-separated words. Relevant documents have grade $\geq1$ (DL: grade $\geq2$ in brackets).}
\label{tab:datasets}
\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{lrrrr}
\toprule
Dataset & Queries & Documents & Query length & Rel./query \\
\midrule""")
    for i, r in enumerate(rows):
        if i == len([x for x in rows if x["graded"]]) and b:
            print(r"\midrule")
            print(r"\multicolumn{5}{l}{\emph{BRIGHT}} \\")
        rel = f"{r['rel']:.1f}" + (f" ({r['rel2']:.1f})" if r["rel2"] is not None else "")
        name = r["name"] if r["graded"] else r"\quad " + r["name"]
        print(f"{name} & {r['n']} & {fmt_docs(r['docs']).replace(',', '{,}')} & {r['qlen']:.1f} & {rel} \\\\")
    print(r"""\bottomrule
\end{tabular}
\end{table}""")


if __name__ == "__main__":
    main()
