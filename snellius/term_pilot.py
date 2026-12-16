"""Offline pilot for term-based ThinkQE expansions (no GPU, no new LLM calls).

Goal 1 - does a term representation help or hurt?
    For every saved run, rebuild the FINAL query (after round 3) from the same accumulated expansions as
    a weighted term query (Rocchio, following Jedidi & Lin, SIGIR 2026) instead of ThinkQE's string
    concatenation, retrieve with the same BM25, and compare nDCG@10 per query.
      baseline  : ThinkQE's own round-3 ranking (bm25-aug3_result_retrieval.trec)
      T1-rocchio: w(t) = alpha * tf_q0(t) + beta * mean_i tf_exp_i(t)   (tf = length-normalised counts)
                  expansion terms: DF > 0, DF/N <= df_max, top-k by the beta part; boosts in Lucene
    Caveat: only the last retrieval changes; rounds 1-3 still saw documents retrieved by concatenation.

Goal 2 - is there a cheap signal that says "another round will not help"?
    After round t (t = 1, 2), compute signals and test whether they predict that round t+1 improves
    nDCG@10 (AUC), then replay simple stopping rules: nDCG vs average number of rounds, against fixed
    1/2/3 rounds and the per-query oracle.
      stability : overlap of the top-10 of rounds t-1 and t (works for passage expansions too = baseline)
      novelty   : share of round t's expansion-term weight on terms not seen before (q0 + rounds < t)
      drift     : 1 - cosine(accumulated expansion term vector after t, after t-1)  (t=1: vs q0)
      top1      : BM25 score of the top document in round t
      gap       : (s1 - s10) / s1 in round t
    Thresholds are chosen on the same data here, so the stopping curve is optimistic: a pilot only.

Usage (repo root, inside a CPU job; needs the thinkqe_310 env for pyserini/Java):
    python snellius/term_pilot.py --datasets bright
    python snellius/term_pilot.py --datasets all --model DeepSeek-R1-Distill-Qwen-14B --variant batched
Writes a per-query CSV next to the printed tables (--csv).
"""
import argparse
import csv
import json
import math
import os
from collections import Counter, defaultdict

BRIGHT = ["biology", "earth_science", "economics", "psychology", "robotics", "stackoverflow",
          "sustainable_living"]
DL = {"dl19": "dl19-passage", "dl20": "dl20-passage"}
THINK = "</think>"


# ----------------------------------------------------------------------------- Lucene access
class LuceneBackend:
    """Everything that needs Pyserini/Java, in one place (so the rest can be tested without it)."""

    def __init__(self, dataset, bright_dir):
        from pyserini.index.lucene import IndexReader
        from pyserini.search.lucene import LuceneSearcher, querybuilder
        from pyserini.analysis import get_lucene_analyzer
        if dataset in DL:
            self.searcher = LuceneSearcher.from_prebuilt_index("msmarco-v1-passage")
            self.reader = IndexReader.from_prebuilt_index("msmarco-v1-passage")
        else:
            path = os.path.join(bright_dir, "pyserini_indexes", dataset)
            self.searcher = LuceneSearcher(path)
            self.reader = IndexReader(path)
        self.qb = querybuilder
        self.raw = get_lucene_analyzer(stemming=False, stopwords=False)  # terms are already analysed
        self.N = self.reader.stats()["documents"]
        self._df = {}

    def analyze(self, text):
        return self.reader.analyze(text)

    def df(self, term):
        if term not in self._df:
            d, _ = self.reader.get_term_counts(term, analyzer=None)
            self._df[term] = d or 0
        return self._df[term]

    def search_weighted(self, weights, k=1000):
        qb = self.qb
        should = qb.JBooleanClauseOccur["should"].value
        b = qb.get_boolean_query_builder()
        for term, w in weights.items():
            b.add(qb.get_boost_query(qb.get_term_query(term, analyzer=self.raw), float(w)), should)
        hits = self.searcher.search(b.build(), k=k)
        return [(h.docid, h.score) for h in hits]


# ----------------------------------------------------------------------------- helpers
def read_run(path):
    ranked = defaultdict(list)
    with open(path) as f:
        for line in f:
            qid, _, docid, rank, score, *_ = line.split()
            ranked[qid].append((int(rank), docid, float(score)))
    return {q: [(d, s) for _, d, s in sorted(v)] for q, v in ranked.items()}


def read_qrels(dataset, bright_dir):
    rel = defaultdict(dict)
    if dataset in DL:
        # Local copy first: get_qrels() may try to download, which hangs on Snellius compute nodes.
        local = os.path.expanduser(f"~/.cache/anserini/topics-and-qrels/qrels.{DL[dataset]}.txt")
        if os.path.exists(local):
            with open(local) as f:
                for line in f:
                    q, _, d, r = line.split()
                    rel[q][d] = int(r)
        else:
            print(f"  (no local qrels at {local}; using pyserini get_qrels, needs network)", flush=True)
            from pyserini.search import get_qrels
            for q, docs in get_qrels(DL[dataset]).items():
                for d, r in docs.items():
                    rel[str(q)][str(d)] = int(r)
    else:
        with open(os.path.join(bright_dir, "pyserini_qrels", f"{dataset}.tsv")) as f:
            for line in f:
                q, _, d, r = line.split()
                rel[q][d] = int(r)
    return rel


def ndcg10(docids, qrel):
    """trec_eval ndcg_cut.10 conventions: gain = label, log2(rank+1) discount."""
    dcg = sum(qrel.get(d, 0) / math.log2(i + 2) for i, d in enumerate(docids[:10]))
    ideal = sorted((g for g in qrel.values() if g > 0), reverse=True)[:10]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg > 0 else 0.0


def answer(response):
    return response.split(THINK)[-1]


def tfvec(tokens):
    if not tokens:
        return {}
    c = Counter(tokens)
    n = sum(c.values())
    return {t: v / n for t, v in c.items()}


def add(a, b, w=1.0):
    out = dict(a)
    for t, v in b.items():
        out[t] = out.get(t, 0.0) + w * v
    return out


def mean_vec(vecs):
    out = {}
    for v in vecs:
        out = add(out, v, 1.0 / len(vecs))
    return out


def cosine(a, b):
    num = sum(v * b.get(t, 0.0) for t, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return num / (na * nb) if na and nb else 0.0


def keep_terms(vec, backend, df_max):
    """Expansion-term filter: in the index, and not too common."""
    return {t: v for t, v in vec.items() if 0 < backend.df(t) <= df_max * backend.N}


def rocchio(q0_vec, exp_vecs, backend, k, alpha, beta, df_max):
    exp = keep_terms(mean_vec(exp_vecs), backend, df_max)
    top = dict(sorted(exp.items(), key=lambda x: -x[1])[:k])
    q0 = {t: v for t, v in q0_vec.items() if backend.df(t) > 0}
    w = add({t: alpha * v for t, v in q0.items()}, top, beta)
    if len(w) > 1000:  # Lucene's default maxClauseCount is 1024
        w = dict(sorted(w.items(), key=lambda x: -x[1])[:1000])
    return w


def auc(scores, labels):
    """P(score of a positive > score of a negative), ties count 1/2 (Mann-Whitney)."""
    pairs = sorted(zip(scores, labels))
    n_pos = sum(labels)
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = (i + j + 1) / 2  # ranks are 1-based
        rank_sum += avg_rank * sum(l for _, l in pairs[i:j])
        i = j
    return (rank_sum - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def sign_flip_p(diffs, n_perm=20000, seed=0):
    import random
    rnd = random.Random(seed)
    obs = abs(sum(diffs))
    hits = sum(abs(sum(d if rnd.random() < 0.5 else -d for d in diffs)) >= obs - 1e-12
               for _ in range(n_perm))
    return (hits + 1) / (n_perm + 1)


# ----------------------------------------------------------------------------- per run
def process_run(folder, dataset, qrels, backend, args):
    """Returns per-query rows: nDCG per round, T1 nDCG, and signals after rounds 1 and 2."""
    runs = [read_run(os.path.join(folder, f"bm25-aug{r}_result_retrieval.trec")) for r in range(4)]
    with open(os.path.join(folder, "bm25-aug0_result_retrieval.trec.topics.jsonl")) as f:
        q0_text = {str(q): t for q, t in (json.loads(line) for line in f)}
    resp = []
    for r in (1, 2, 3):
        with open(os.path.join(folder, f"bm25-aug{r}_result_retrieval.trec.responses.json")) as f:
            resp.append({str(q): v for q, v in json.load(f).items()})

    rows = []
    for qid in runs[0]:
        if qid not in qrels or not any(g > 0 for g in qrels[qid].values()):
            continue
        q0 = tfvec(backend.analyze(q0_text[qid]))
        exp_by_round = [[tfvec(backend.analyze(answer(x))) for x in resp[r].get(qid, [])] for r in range(3)]
        row = {"dataset": dataset, "qid": qid,
               **{f"ndcg{r}": ndcg10([d for d, _ in runs[r].get(qid, [])], qrels[qid]) for r in range(4)}}

        # goal 1: final query as weighted terms from all accumulated expansions
        all_exp = [v for rnd in exp_by_round for v in rnd if v]
        w = rocchio(q0, all_exp, backend, args.k, args.alpha, args.beta, args.df_max) if all_exp else q0
        row["ndcg_t1"] = ndcg10([d for d, _ in backend.search_weighted(w)], qrels[qid])
        row["t1_terms"] = len(w)

        # goal 2: signals after round t (t = 1, 2) -> does round t+1 help?
        seen = set(keep_terms(q0, backend, 1.0))
        acc_prev = q0
        for t in (1, 2, 3):
            cur = mean_vec([v for v in exp_by_round[t - 1] if v]) if any(exp_by_round[t - 1]) else {}
            cur_f = keep_terms(cur, backend, args.df_max)
            mass = sum(cur_f.values())
            novelty = sum(v for term, v in cur_f.items() if term not in seen) / mass if mass else 0.0
            acc = mean_vec([v for rnd in exp_by_round[:t] for v in rnd if v]) or q0
            drift = 1.0 - cosine(acc, acc_prev)
            top_prev = {d for d, _ in runs[t - 1].get(qid, [])[:10]}
            top_cur = runs[t].get(qid, [])
            stability = len(top_prev & {d for d, _ in top_cur[:10]}) / 10.0
            s = [x for _, x in top_cur[:10]]
            row.update({f"novelty{t}": novelty, f"drift{t}": drift, f"stability{t}": stability,
                        f"top1_{t}": s[0] if s else 0.0,
                        f"gap{t}": (s[0] - s[-1]) / s[0] if len(s) > 1 and s[0] else 0.0})
            seen |= set(cur_f)
            acc_prev = acc
        rows.append(row)
    return rows


# ----------------------------------------------------------------------------- reporting
SIGNALS = ["stability", "novelty", "drift", "top1", "gap"]


def report_goal1(rows, by_dataset):
    print("\n=== Goal 1: final query as weighted terms (T1) vs ThinkQE concatenation, nDCG@10 x100 ===")
    print(f"{'dataset':20s} {'n':>5s} {'BM25':>6s} {'ThinkQE':>8s} {'T1':>6s} {'T1-TQE':>7s} {'p':>7s}")
    groups = list(by_dataset) + (["BRIGHT pooled"] if any(r["dataset"] in BRIGHT for r in rows) else [])
    for g in groups:
        sel = [r for r in rows if (r["dataset"] in BRIGHT if g == "BRIGHT pooled" else r["dataset"] == g)]
        if not sel:
            continue
        # average over seeds per query first
        per_q = defaultdict(list)
        for r in sel:
            per_q[(r["dataset"], r["qid"])].append(r)
        agg = [{k: sum(x[k] for x in v) / len(v) for k in ("ndcg0", "ndcg3", "ndcg_t1")} for v in per_q.values()]
        m = lambda k: 100 * sum(a[k] for a in agg) / len(agg)
        diffs = [a["ndcg_t1"] - a["ndcg3"] for a in agg]
        print(f"{g:20s} {len(agg):5d} {m('ndcg0'):6.1f} {m('ndcg3'):8.1f} {m('ndcg_t1'):6.1f} "
              f"{m('ndcg_t1') - m('ndcg3'):+7.1f} {sign_flip_p(diffs):7.4f}")
    terms = [r["t1_terms"] for r in rows]
    print(f"(T1 query size: median {sorted(terms)[len(terms) // 2]} terms; p = paired sign-flip test, uncorrected)")


def report_goal2(rows):
    print("\n=== Goal 2: does a signal after round t predict that round t+1 improves nDCG@10? ===")
    print("AUC: 0.5 = no information; direction '+' = high value means the next round helps")
    print(f"{'signal':12s} {'t=1':>12s} {'t=2':>12s} {'pooled':>12s}")
    best = {}
    for s in SIGNALS:
        cells, xs_all, ys_all = [], [], []
        for t in (1, 2):
            xs = [r[f"{s}{t}" if s not in ("top1",) else f"top1_{t}"] for r in rows]
            ys = [int(r[f"ndcg{t + 1}"] > r[f"ndcg{t}"]) for r in rows]
            a = auc(xs, ys)
            cells.append(f"{max(a, 1 - a):.3f} ({'+' if a >= 0.5 else '-'})")
            xs_all += [x if a >= 0.5 else -x for x in xs]
            ys_all += ys
        a = auc(xs_all, ys_all)
        best[s] = a
        print(f"{s:12s} {cells[0]:>12s} {cells[1]:>12s} {a:12.3f}")
    helps = [int(r["ndcg2"] > r["ndcg1"]) for r in rows] + [int(r["ndcg3"] > r["ndcg2"]) for r in rows]
    print(f"(next round helps in {100 * sum(helps) / len(helps):.0f}% of query-round cases)")

    print("\n=== Stopping rules: mean nDCG@10 x100 vs average rounds (thresholds fit on these data) ===")
    n = len(rows)
    fixed = {k: 100 * sum(r[f"ndcg{k}"] for r in rows) / n for k in (1, 2, 3)}
    oracle = 100 * sum(max(r["ndcg1"], r["ndcg2"], r["ndcg3"]) for r in rows) / n
    print("fixed:  " + "  ".join(f"{k} rounds {v:.1f}" for k, v in fixed.items()) + f"   oracle {oracle:.1f}")
    for s in SIGNALS:
        key = (lambda t: f"top1_{t}") if s == "top1" else (lambda t, s=s: f"{s}{t}")
        line = []
        for qtl in (0.2, 0.4, 0.6, 0.8):
            thr = {}
            for t in (1, 2):
                xs = [r[key(t)] for r in rows]
                ys = [int(r[f"ndcg{t + 1}"] > r[f"ndcg{t}"]) for r in rows]
                d = 1 if auc(xs, ys) >= 0.5 else -1  # orient so that low oriented value = "will not help"
                vals = sorted(d * x for x in xs)
                thr[t] = (d, vals[int(qtl * (len(vals) - 1))])
            tot, rounds = 0.0, 0
            for r in rows:
                stop = None
                for t in (1, 2):
                    d, th = thr[t]
                    if d * r[key(t)] <= th:
                        stop = t
                        break
                stop = stop or 3
                tot += r[f"ndcg{stop}"]
                rounds += stop
            line.append(f"q{int(qtl * 100)}: {100 * tot / n:.1f}@{rounds / n:.2f}")
        print(f"{s:10s} " + "  ".join(line))
    print("(q20 = stop when the signal is in the lowest 20% of 'will help'; value@average rounds)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default=os.path.expanduser("~/thinkqe_results/outputs"),
                    help="run folders; default is the home backup (scratch is purged after ~14 days)")
    ap.add_argument("--bright_dir", default="bright/data")
    ap.add_argument("--model", default="DeepSeek-R1-Distill-Qwen-14B")
    ap.add_argument("--variant", default="batched")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--datasets", default="bright", help="bright | dl | all | comma-separated")
    ap.add_argument("--k", type=int, default=64, help="expansion terms kept (fixed in advance)")
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--beta", type=float, default=0.75)
    ap.add_argument("--df_max", type=float, default=0.10, help="drop terms in more than this share of docs")
    ap.add_argument("--csv", default=os.path.expanduser("~/thinkqe_results/term_pilot_perquery.csv"))
    ap.add_argument("--backend", default="lucene", help=argparse.SUPPRESS)
    args = ap.parse_args()

    ds = {"bright": BRIGHT, "dl": list(DL), "all": list(DL) + BRIGHT}.get(args.datasets, args.datasets.split(","))
    rows = []
    for d in ds:
        print(f"[{d}] opening index ...", flush=True)
        backend = LuceneBackend(d, args.bright_dir) if args.backend == "lucene" else args.backend(d)
        print(f"[{d}] loading qrels ...", flush=True)
        qrels = read_qrels(d, args.bright_dir) if args.backend == "lucene" else args.backend.qrels(d)
        for s in args.seeds.split(","):
            folder = os.path.join(args.out_dir, f"{d}_{args.model}__{args.variant}_s{s}")
            need = ([f"bm25-aug{r}_result_retrieval.trec" for r in range(4)]
                    + ["bm25-aug0_result_retrieval.trec.topics.jsonl"]
                    + [f"bm25-aug{r}_result_retrieval.trec.responses.json" for r in (1, 2, 3)])
            missing = [n for n in need if not os.path.exists(os.path.join(folder, n))]
            if missing:
                print(f"  skipped (missing {len(missing)} file(s), e.g. {missing[0]}): {folder}")
                continue
            new = process_run(folder, d, qrels, backend, args)
            for r in new:
                r["seed"] = s
            rows += new
            print(f"  {d} s{s}: {len(new)} queries", flush=True)
    if not rows:
        print("No runs found.")
        return
    report_goal1(rows, ds)
    report_goal2(rows)
    os.makedirs(os.path.dirname(args.csv), exist_ok=True)
    with open(args.csv, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"\nPer-query rows written to {args.csv}")


if __name__ == "__main__":
    main()
