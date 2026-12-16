"""Offline test: can we turn ThinkQE's text expansions into a BETTER final query? (no GPU, no new LLM calls)

ThinkQE's final query (original code, progressive_query_rewrite):
    "\n".join([query] * n + all_expansions).lower(),  n = max(1, int(#words(expansions) / (#words(query) * 3)))
searched as a bag of words, i.e. every analysed term gets boost = its raw count. Variant A rebuilds exactly
that term query, so it should reproduce ThinkQE's round-3 ranking (sanity check). Every other variant keeps
A's query part and A's total expansion weight (so the 1:3 query/expansion balance is unchanged) and only
REDISTRIBUTES weight among expansion terms, using extra information:

    A  concat     : raw counts (= ThinkQE)
    B  idf_select : keep the top-128 expansion terms by count x IDF, drop the rest
    C  agreement  : count x (share of the 6 expansions that contain the term)
    D  grounded   : count x (0.1 + share of the round-3 feedback ranking's top-10 docs that contain the term)
    E  idf_weight : count x IDF  (BM25 applies IDF again at search time, so this is effectively IDF^2)

Only the final retrieval changes; rounds 1-3 are as ThinkQE ran them. BM25 parameters follow ThinkQE:
k1=0.82, b=0.68 on MS MARCO, Pyserini defaults (0.9, 0.4) on BRIGHT.
Primary comparisons (fixed in advance): B, C, D, E vs A, nDCG@10, per-query mean over seeds, paired
sign-flip test, Holm over 8 tests (4 variants x {DL, BRIGHT}).

Usage (repo root, CPU job, thinkqe_310 env):
    python snellius/better_query.py --datasets bright --csv ~/thinkqe_results/bq_bright.csv
    python snellius/better_query.py --datasets dl19 --seeds 0 --csv ~/thinkqe_results/bq_dl19_s0.csv
    python snellius/better_query.py --report ~/thinkqe_results/bq_*.csv      # merge CSVs, print tables
"""
import argparse
import csv
import glob
import json
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from term_pilot import (BRIGHT, DL, LuceneBackend, ndcg10, read_qrels, read_run, sign_flip_p)  # noqa: E402

VARIANTS = ["A_concat", "B_idf_select", "C_agreement", "D_grounded", "E_idf_weight"]
TOPK_SELECT = 128


def answer(response):
    """Exactly ThinkQE's extract_answer (note the newline: without '</think>\n' the whole response is used)."""
    return response.split("</think>\n")[-1]

GROUND_EPS = 0.1
MAX_CLAUSES = 1024


# ----------------------------------------------------------------------------- query construction
def thinkqe_repeat(query, expansions, weight=3.0):
    n = int(len("\n".join(expansions).split()) / (len(query.split()) * weight))
    return max(n, 1)


def idf(backend, t):
    df = backend.df(t)
    return math.log(1 + (backend.N - df + 0.5) / (df + 0.5))


def rescale(f, mass):
    s = sum(f.values())
    return {t: mass * v / s for t, v in f.items() if v > 0} if s > 0 else {}


def build_queries(q_text, expansions, backend, fb_doc_terms):
    """Returns {variant: {term: weight}}. fb_doc_terms: list of term sets of the feedback top-10 docs."""
    n = thinkqe_repeat(q_text, expansions)
    q_part = {t: n * c for t, c in Counter(backend.analyze(q_text.lower())).items()}
    exp_tokens = [backend.analyze(e.lower()) for e in expansions]
    counts = Counter(t for toks in exp_tokens for t in toks)
    counts = {t: c for t, c in counts.items() if backend.df(t) > 0}     # terms not in the index score nothing
    mass = sum(counts.values())
    sets = [set(toks) for toks in exp_tokens]

    f = {"A_concat": dict(counts)}
    by_tfidf = sorted(counts, key=lambda t: -counts[t] * idf(backend, t))[:TOPK_SELECT]
    f["B_idf_select"] = {t: counts[t] for t in by_tfidf}
    f["C_agreement"] = {t: c * sum(t in s for s in sets) / len(sets) for t, c in counts.items()}
    nd = max(len(fb_doc_terms), 1)
    f["D_grounded"] = {t: c * (GROUND_EPS + sum(t in s for s in fb_doc_terms) / nd) for t, c in counts.items()}
    f["E_idf_weight"] = {t: c * idf(backend, t) for t, c in counts.items()}

    out = {}
    for v in VARIANTS:
        e = dict(counts) if v == "A_concat" else rescale(f[v], mass)   # A: exactly ThinkQE's raw counts
        w = dict(q_part)
        for t, x in e.items():
            w[t] = w.get(t, 0.0) + x
        out[v] = w
    return out


# ----------------------------------------------------------------------------- per run
def doc_terms(backend, docid, cache):
    if docid not in cache:
        d = backend.searcher.doc(docid)
        raw = (d.raw() or d.contents() or "") if d is not None else ""
        try:
            j = json.loads(raw)
            raw = j.get("contents") or j.get("text") or raw
        except (ValueError, TypeError, AttributeError):
            pass
        cache[docid] = set(backend.analyze(raw))
    return cache[docid]


def process_run(folder, dataset, qrels, backend, doc_cache):
    runs = {r: read_run(os.path.join(folder, f"bm25-aug{r}_result_retrieval.trec")) for r in (2, 3)}
    with open(os.path.join(folder, "bm25-aug0_result_retrieval.trec.topics.jsonl")) as f:
        q_text = {str(q): t for q, t in (json.loads(line) for line in f)}
    resp = []
    for r in (1, 2, 3):
        with open(os.path.join(folder, f"bm25-aug{r}_result_retrieval.trec.responses.json")) as f:
            resp.append({str(q): v for q, v in json.load(f).items()})

    rows = []
    for qid in runs[3]:
        if qid not in qrels or not any(g > 0 for g in qrels[qid].values()):
            continue
        expansions = [answer(x) for rnd in resp for x in rnd.get(qid, [])]
        fb = [doc_terms(backend, d, doc_cache) for d, _ in runs[2].get(qid, [])[:10]]   # round-3 feedback ranking
        row = {"dataset": dataset, "qid": qid, "ndcg_thinkqe": ndcg10([d for d, _ in runs[3][qid]], qrels[qid])}
        for v, w in build_queries(q_text[qid], expansions, backend, fb).items():
            if len(w) > MAX_CLAUSES:   # ThinkQE's own query would have failed too; keep the heaviest terms
                w = dict(sorted(w.items(), key=lambda x: -x[1])[:MAX_CLAUSES])
                row["clipped"] = 1
            hits = [d for d, _ in backend.search_weighted(w)]
            row[v] = ndcg10(hits, qrels[qid])
            if v == "A_concat":
                row["A_top10_overlap"] = len(set(hits[:10]) & {d for d, _ in runs[3][qid][:10]}) / 10
            row[f"{v}_terms"] = len(w)
        row.setdefault("clipped", 0)
        rows.append(row)
    return rows


# ----------------------------------------------------------------------------- reporting
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def report(rows):
    for r in rows:
        for k in ["ndcg_thinkqe", "A_top10_overlap", "clipped"] + VARIANTS:
            r[k] = float(r[k])
    per_q = defaultdict(list)
    for r in rows:
        per_q[(r["dataset"], r["qid"])].append(r)
    agg = {k: {c: sum(x[c] for x in v) / len(v) for c in ["ndcg_thinkqe", "A_top10_overlap", "clipped"] + VARIANTS}
           for k, v in per_q.items()}
    ds = [d for d in list(DL) + BRIGHT if any(k[0] == d for k in agg)]

    print("\n=== Sanity: A (rebuilt ThinkQE query) vs ThinkQE's saved round-3 ranking")
    print(f"{'dataset':20s} {'n':>4s} {'ThinkQE':>8s} {'A':>6s} {'top10 overlap':>14s} {'clipped':>8s}")
    for d in ds:
        a = [v for k, v in agg.items() if k[0] == d]
        m = lambda c: 100 * sum(x[c] for x in a) / len(a)
        print(f"{d:20s} {len(a):4d} {m('ndcg_thinkqe'):8.1f} {m('A_concat'):6.1f} "
              f"{sum(x['A_top10_overlap'] for x in a) / len(a):14.3f} {sum(x['clipped'] > 0 for x in a):8d}")

    print("\n=== nDCG@10 per dataset (x100, per-query mean over seeds)")
    print(f"{'dataset':20s} " + " ".join(f"{v:>13s}" for v in VARIANTS))
    means = {}
    for d in ds:
        a = [v for k, v in agg.items() if k[0] == d]
        means[d] = {v: 100 * sum(x[v] for x in a) / len(a) for v in VARIANTS}
        print(f"{d:20s} " + " ".join(f"{means[d][v]:13.1f}" for v in VARIANTS))
    br = [d for d in ds if d in BRIGHT]
    if br:
        print(f"{'BRIGHT avg':20s} " + " ".join(f"{sum(means[d][v] for d in br) / len(br):13.1f}" for v in VARIANTS))

    print("\n=== Primary: each variant vs A (Holm over the tests below)")
    tests = []
    for g, members in [("DL", [d for d in ds if d in DL]), ("BRIGHT", br)]:
        if not members:
            continue
        a = [v for k, v in agg.items() if k[0] in members]
        for v in VARIANTS[1:]:
            diffs = [x[v] - x["A_concat"] for x in a]
            # BRIGHT: macro average over datasets for the effect, pooled queries for the test
            eff = (sum(sum(x[v] - x["A_concat"] for k, x in agg.items() if k[0] == d) /
                       sum(1 for k in agg if k[0] == d) for d in members) / len(members))
            tests.append((g, v, 100 * eff, sign_flip_p(diffs), sum(x > 0 for x in diffs), sum(x < 0 for x in diffs)))
    adj = holm([t[3] for t in tests])
    print(f"{'group':7s} {'variant':14s} {'delta':>7s} {'p':>8s} {'p_holm':>8s} {'wins':>6s} {'losses':>7s}")
    for t, ph in zip(tests, adj):
        print(f"{t[0]:7s} {t[1]:14s} {t[2]:+7.2f} {t[3]:8.4f} {ph:8.4f} {t[4]:6d} {t[5]:7d}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default=os.path.expanduser("~/thinkqe_results/outputs"))
    ap.add_argument("--bright_dir", default="bright/data")
    ap.add_argument("--model", default="DeepSeek-R1-Distill-Qwen-14B")
    ap.add_argument("--variant", default="batched")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--datasets", default="bright", help="bright | dl | all | comma-separated")
    ap.add_argument("--csv", default=os.path.expanduser("~/thinkqe_results/bq_perquery.csv"))
    ap.add_argument("--report", nargs="*", help="only merge these CSVs (globs ok) and print the tables")
    ap.add_argument("--backend", default="lucene", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.report:
        rows = []
        for pat in args.report:
            for p in sorted(glob.glob(os.path.expanduser(pat))):
                with open(p) as f:
                    rows += list(csv.DictReader(f))
        print(f"{len(rows)} rows")
        report(rows)
        return

    ds = {"bright": BRIGHT, "dl": list(DL), "all": list(DL) + BRIGHT}.get(args.datasets, args.datasets.split(","))
    rows = []
    for d in ds:
        print(f"[{d}] opening index ...", flush=True)
        backend = LuceneBackend(d, args.bright_dir) if args.backend == "lucene" else args.backend(d)
        if d in DL and args.backend == "lucene":
            backend.searcher.set_bm25(0.82, 0.68)   # as ThinkQE does for msmarco-v1-passage
        print(f"[{d}] loading qrels ...", flush=True)
        qrels = read_qrels(d, args.bright_dir) if args.backend == "lucene" else args.backend.qrels(d)
        doc_cache = {}
        for s in args.seeds.split(","):
            folder = os.path.join(args.out_dir, f"{d}_{args.model}__{args.variant}_s{s}")
            need = [f"bm25-aug{r}_result_retrieval.trec" for r in (2, 3)] \
                + ["bm25-aug0_result_retrieval.trec.topics.jsonl"] \
                + [f"bm25-aug{r}_result_retrieval.trec.responses.json" for r in (1, 2, 3)]
            missing = [n for n in need if not os.path.exists(os.path.join(folder, n))]
            if missing:
                print(f"  skipped (missing {len(missing)} file(s), e.g. {missing[0]}): {folder}", flush=True)
                continue
            new = process_run(folder, d, qrels, backend, doc_cache)
            for r in new:
                r["seed"] = s
            rows += new
            print(f"  {d} s{s}: {len(new)} queries", flush=True)
    if not rows:
        print("No runs found.")
        return
    os.makedirs(os.path.dirname(args.csv), exist_ok=True)
    with open(args.csv, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"\nPer-query rows written to {args.csv}", flush=True)
    report(rows)


if __name__ == "__main__":
    main()
