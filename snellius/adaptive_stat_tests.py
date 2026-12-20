"""Fisher randomization tests (ranx) on nDCG@10: AdaThinkQE stopping rules vs ThinkQE's final round.

Source: Alex Raudvee's AdaThinkQE BRIGHT analysis (/scratch-shared/araudvee/thinkqe).
All replays use the same saved fixed-3-round trajectories (Qwen3.6-27B-FP8, seed 0; the runs
labelled `ada-lexical-information-gain_lig010`, whose 0.10 threshold never fired). For every query
and stopping rule we take the ranking of the round where the rule stops (first of rounds 1-2 that
qualifies, otherwise round 3), read from `bm25-aug<r>_result_retrieval.trec`. Rules:
  ranking convergence  stop when top-10 Jaccard vs previous round >= t   (analysis/.../query_jaccard.csv)
  lexical gain         stop when IDF-weighted new-term gain       <= t   (query_gains.csv)
  semantic novelty     stop when embedding novelty of new top-10  <= t   (query_novelty.csv)
The control is round 3 (= ThinkQE final ranking). The live ranking-convergence run (j080, its own
expansions) is added as a separate, unmatched row.

nDCG@10 follows the repo's BRIGHT evaluation (trec_eval ndcg_cut.10, pyserini_qrels, no excluded ids):
documents are ordered as trec_eval does (score desc, then docid desc) before they go to ranx.

Usage: python snellius/adaptive_stat_tests.py [--n_permutations 10000] [--max_p 0.05] [--out_dir DIR]
"""
import argparse
import csv
import json
import os
from collections import defaultdict

import numpy as np
from ranx import Qrels, Run, compare, evaluate
from ranx.statistical_tests import fisher_randomization_test

DOMAINS = ["biology", "earth_science", "economics", "psychology", "robotics", "stackoverflow", "sustainable_living"]
SRC = "/scratch-shared/araudvee/thinkqe"
FIXED = "{src}/outputs/{d}_Qwen3.6-27B-FP8__ada-lexical-information-gain_lig010-r3_batched_s0"
LIVE_J080 = "{src}/outputs/{d}_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0"
RULES = {  # name -> (analysis folder, csv, score column, stop test)
    "ranking": ("bright_ranking_convergence", "query_jaccard.csv", "jaccard", lambda s, t: s >= t),
    "lexical": ("bright_lexical_gain", "query_gains.csv", "lexical_gain", lambda s, t: s <= t),
    "semantic": ("bright_semantic_novelty", "query_novelty.csv", "semantic_novelty", lambda s, t: s <= t),
}
LABEL = {"ranking": "Ranking ≥{}", "lexical": "Lexical ≤{}", "semantic": "Semantic ≤{}"}
# rows of the "Matched replays" table (main family) and the other thresholds highlighted in the report
MAIN = [("ranking", "0.80"), ("lexical", "0.50"), ("semantic", "0.050"), ("semantic", "0.125"), ("semantic", "0.150")]
EXTRA = [("ranking", t) for t in ["0.40", "0.50", "0.65", "0.90"]] + \
        [("lexical", t) for t in ["0.35", "0.38", "0.40", "0.45", "0.55"]] + \
        [("semantic", t) for t in ["0.000", "0.025", "0.075", "0.100"]]
BASE = "Fixed R3 (ThinkQE final)"


def read_trec(path, depth):
    """qid -> docids in trec_eval order (score desc, docid desc), cut at depth."""
    rows = defaultdict(list)
    with open(path) as f:
        for line in f:
            qid, _, doc, _, score, _ = line.split()
            rows[qid].append((float(score), doc))
    return {q: [d for _, d in sorted(v, reverse=True)[:depth]] for q, v in rows.items()}


def to_run(docs_by_qid, name, depth=10):
    """ranx Run with strictly decreasing scores; only the top 10 are needed for nDCG@10 (and keep ranx fast)."""
    return Run({q: {d: float(depth - i) for i, d in enumerate(docs[:depth])} for q, docs in docs_by_qid.items()}, name=name)


def holm(pvals):
    order = np.argsort(pvals)
    adj, running = np.empty(len(pvals)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adj[i] = running
    return adj


def fmt_p(p, n_perm):
    return f"<{1 / n_perm:.0e}" if p == 0 else (f"{p:.1e}" if p < 1e-3 else f"{p:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC)
    ap.add_argument("--qrels_dir", default=os.path.join(os.path.dirname(__file__), "..", "bright/data/pyserini_qrels"))
    ap.add_argument("--out_dir", default=f"/scratch-shared/{os.environ['USER']}/thinkqe/outputs/adaptive_stat_tests")
    ap.add_argument("--n_permutations", type=int, default=100000)
    ap.add_argument("--max_p", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--depth", type=int, default=100, help="ranking depth kept in runs / written trec files")
    args = ap.parse_args()
    os.makedirs(f"{args.out_dir}/runs", exist_ok=True)

    # ---- qrels and per-round rankings (query ids prefixed with the domain) ----
    qrels, rounds, live = defaultdict(dict), {r: {} for r in range(4)}, {}
    for d in DOMAINS:
        with open(f"{args.qrels_dir}/{d}.tsv") as f:
            for line in f:
                q, _, doc, rel = line.split()
                if int(rel) > 0:
                    qrels[f"{d}/{q}"][doc] = int(rel)
        for r in range(4):
            for q, docs in read_trec(f"{FIXED.format(src=args.src, d=d)}/bm25-aug{r}_result_retrieval.trec", args.depth).items():
                rounds[r][f"{d}/{q}"] = docs
        for q, docs in read_trec(f"{LIVE_J080.format(src=args.src, d=d)}/final_result_retrieval.trec", args.depth).items():
            live[f"{d}/{q}"] = docs
    qrels = Qrels(dict(qrels))
    qids = sorted(rounds[3])
    assert set(qids) == set(qrels.keys()) and all(set(rounds[r]) == set(qids) for r in range(4)) and set(live) == set(qids)

    # ---- per-query stopping scores from the analysis CSVs ----
    scores, logged_ndcg = {}, {}
    for rule, (folder, fname, col, _) in RULES.items():
        scores[rule] = {}
        with open(f"{args.src}/analysis/{folder}/{fname}") as f:
            for row in csv.DictReader(f):
                key = (f"{row['split']}/{row['query_id']}", int(row["round"]))
                scores[rule][key] = float(row[col])
                logged_ndcg[key] = float(row["ndcg_at_10"])

    # ---- systems: name -> (per-query stop round or None, docs) ----
    systems = {}
    for r, label in [(0, "BM25 (round 0)"), (1, "Fixed R1"), (2, "Fixed R2"), (3, BASE)]:
        systems[label] = ({q: r for q in qids}, rounds[r])
    for rule, t in MAIN + EXTRA:
        test = RULES[rule][3]
        stop = {q: next((r for r in (1, 2) if test(scores[rule][(q, r)], float(t))), 3) for q in qids}
        systems[LABEL[rule].format(t)] = (stop, {q: rounds[stop[q]][q] for q in qids})
    live_rounds = {}
    for d in DOMAINS:
        summ = json.load(open(f"{LIVE_J080.format(src=args.src, d=d)}/adaptive_summary.json"))
        for q, steps in summ["queries"].items():   # list of {round, score, stop_reason}; last entry = final round
            live_rounds[f"{d}/{q}"] = steps[-1]["round"]
    live_label = "Ranking ≥0.80 LIVE run (own trajectories)"
    systems[live_label] = (live_rounds, live)

    runs = {name: to_run(docs, name) for name, (_, docs) in systems.items()}
    per_query = {}
    for name, run in runs.items():
        evaluate(qrels, run, "ndcg@10")   # stores per-query scores in run.scores
        per_query[name] = {q: 100 * run.scores["ndcg@10"][q] for q in qids}

    # ---- validation against the logged numbers ----
    checks = []
    for r, label in [(0, "BM25 (round 0)"), (1, "Fixed R1"), (2, "Fixed R2"), (3, BASE)]:
        diff = max(abs(per_query[label][q] - logged_ndcg[(q, r)]) for q in qids)
        checks.append(f"round {r}: max |ranx - logged per-query nDCG@10| = {diff:.2e}")
    sweeps = {}
    for rule, (folder, *_ ) in RULES.items():
        with open(f"{args.src}/analysis/{folder}/threshold_sweep.csv") as f:
            for row in csv.DictReader(f):
                if row["split"] == "all_splits":
                    sweeps[(rule, float(row["threshold"]))] = row
    for rule, t in MAIN + EXTRA:
        name, row = LABEL[rule].format(t), sweeps[(rule, float(t))]
        stop = systems[name][0]
        counts = [sum(stop[q] == r for q in qids) for r in (1, 2, 3)]
        logged = [int(row[f"stops_round_{r}"]) for r in (1, 2, 3)]
        eq = np.mean([np.mean([per_query[name][q] for q in qids if q.startswith(d + "/")]) for d in DOMAINS])
        checks.append(f"{name}: stops {counts} vs logged {logged}; nDCG {eq:.4f} vs logged {float(row['ndcg_at_10']):.4f}"
                      + ("" if counts == logged and abs(eq - float(row["ndcg_at_10"])) < 1e-6 else "  <-- MISMATCH"))
    for d in DOMAINS:
        m = np.mean([per_query[live_label][q] for q in qids if q.startswith(d + "/")])
        logged = json.load(open(f"{LIVE_J080.format(src=args.src, d=d)}/final_result_retrieval.trec.metrics.json"))["ndcg@10"]
        checks.append(f"live j080 {d}: {m:.2f} vs logged {logged:.2f}")

    # ---- Fisher randomization tests (ranx), each system vs Fixed R3 ----
    # ranx.compare tests all pairs (O(systems^2)); we only need system-vs-control, so we call the same ranx
    # function compare() uses (statistical_tests.fisher_randomization_test) on the per-query nDCG@10 arrays.
    names = list(systems)
    main_names = ["Fixed R1", "Fixed R2"] + [LABEL[r].format(t) for r, t in MAIN]
    extra_names = [LABEL[r].format(t) for r, t in EXTRA]
    scopes = {"all (749 queries pooled)": qids} | {d: [q for q in qids if q.startswith(d + "/")] for d in DOMAINS}
    pvals, wtl = defaultdict(dict), {}
    for scope, qs in scopes.items():
        control = np.array([per_query[BASE][q] / 100 for q in qs])
        for n in names:
            if n == BASE:
                continue
            treat = np.array([per_query[n][q] / 100 for q in qs])
            p, _ = fisher_randomization_test(control, treat, args.n_permutations, args.max_p, args.seed)
            pvals[scope][n] = float(p)
            if scope.startswith("all"):
                wtl[n] = dict(W=int((treat > control).sum()), T=int((treat == control).sum()), L=int((treat < control).sum()))
    pooled = pvals["all (749 queries pooled)"]
    # the standard ranx report (all pairs) for the rows of the main table, pooled over all queries
    report_names = ["BM25 (round 0)", "Fixed R1", "Fixed R2", BASE] + main_names[2:]
    reports = {"all (749 queries pooled)": compare(
        qrels, [runs[n] for n in report_names], ["ndcg@10"], stat_test="fisher", n_permutations=args.n_permutations,
        max_p=args.max_p, random_seed=args.seed, rounding_digits=4)}
    holm_p = dict(zip(main_names, holm(np.array([pooled[n] for n in main_names]))))
    holm_p |= dict(zip(extra_names, holm(np.array([pooled[n] for n in extra_names]))))

    # ---- outputs ----
    def row(n):
        stop = systems[n][0]
        mean_rounds = np.mean([stop[q] for q in qids])
        eq = np.mean([np.mean([per_query[n][q] for q in qids if q.startswith(d + "/")]) for d in DOMAINS])
        pooled_mean = np.mean([per_query[n][q] for q in qids])
        base_eq = np.mean([np.mean([per_query[BASE][q] for q in qids if q.startswith(d + "/")]) for d in DOMAINS])
        return dict(system=n, ndcg10_split_mean=eq, delta=eq - base_eq, ndcg10_query_mean=pooled_mean,
                    avg_rounds=mean_rounds, rounds_saved_pct=100 * (3 - mean_rounds) / 3,
                    p_fisher=pooled.get(n), p_holm=holm_p.get(n),
                    W=wtl.get(n, {}).get("W"), T=wtl.get(n, {}).get("T"), L=wtl.get(n, {}).get("L"),
                    **{f"p_{d}": pvals[d].get(n) for d in DOMAINS})

    table = [row(n) for n in names]
    with open(f"{args.out_dir}/fisher_ndcg10.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    with open(f"{args.out_dir}/per_query_ndcg10.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["query"] + names + [f"stop_round::{n}" for n in names])
        for q in qids:
            w.writerow([q] + [f"{per_query[n][q]:.4f}" for n in names] + [systems[n][0][q] for n in names])
    for n, (_, docs) in systems.items():
        fn = n.replace(" ", "_").replace("≥", "ge").replace("≤", "le").replace("(", "").replace(")", "")
        with open(f"{args.out_dir}/runs/{fn}.trec", "w") as f:
            for q in qids:
                for i, doc in enumerate(docs[q]):
                    f.write(f"{q} Q0 {doc} {i + 1} {len(docs[q]) - i} {fn}\n")

    P = lambda p: "—" if p is None else fmt_p(p, args.n_permutations)
    sig = lambda p: "" if p is None else (" *" if p <= args.max_p else "")
    lines = [f"# Fisher randomization tests (ranx) — nDCG@10, AdaThinkQE vs ThinkQE final round (BRIGHT, Qwen3.6-27B-FP8, seed 0)", "",
             f"ranx 0.3.21 Fisher randomization test (`ranx.statistical_tests.fisher_randomization_test`, the test behind `compare(stat_test='fisher')`; "
             f"n_permutations={args.n_permutations}, random_seed={args.seed}; numba-parallel, so p varies by about ±0.002 between runs), "
             f"two-sided, paired per query; control = **{BASE}**; `*` = p ≤ {args.max_p}. "
             "nDCG@10 = equal-weight mean of the 7 split means (as in the AdaThinkQE report); the pooled test uses all 749 queries "
             "(query-weighted mean in `ndcg10_query_mean`). Holm correction within the main family (table rows) and within the extra thresholds separately.", ""]
    hdr = "| System | nDCG@10 | Δ | Avg rounds | Saved | W/T/L vs R3 (better/tie/worse) | p (Fisher) | p (Holm) |"
    for title, group in [("Main table (matched replays)", ["BM25 (round 0)"] + main_names[:2] + [BASE] + main_names[2:]),
                         ("Other thresholds from the report", extra_names), ("Live run (different trajectories, not matched)", [live_label])]:
        lines += [f"## {title}", "", hdr, "|" + "---|" * 8]
        for r in (x for x in table if x["system"] in group):
            lines.append(f"| {r['system']} | {r['ndcg10_split_mean']:.2f} | {r['delta']:+.2f} | {r['avg_rounds']:.2f} | {r['rounds_saved_pct']:.1f}% | "
                         + (f"{r['W']}/{r['T']}/{r['L']}" if r["W"] is not None else "—")
                         + f" | {P(r['p_fisher'])}{sig(r['p_fisher'])} | {P(r['p_holm'])}{sig(r['p_holm'])} |")
        lines.append("")
    lines += ["## Per split (raw Fisher p vs Fixed R3)", "", "| System | " + " | ".join(DOMAINS) + " |", "|---|" + "---|" * len(DOMAINS)]
    for r in table:
        if r["system"] != BASE:
            lines.append(f"| {r['system']} | " + " | ".join(P(r[f'p_{d}']) + sig(r[f'p_{d}']) for d in DOMAINS) + " |")
    lines += ["", "## Validation against the logged analysis", ""] + [f"- {c}" for c in checks]
    lines += ["", "## ranx report (all pairs, pooled)", "", "```", str(reports["all (749 queries pooled)"]), "```"]
    open(f"{args.out_dir}/fisher_ndcg10.md", "w").write("\n".join(lines) + "\n")
    json.dump({"args": vars(args), "source_runs": [FIXED.format(src=args.src, d=d) for d in DOMAINS]},
              open(f"{args.out_dir}/config.json", "w"), indent=1)
    print("\n".join(lines[:60]))
    print(f"\nwritten to {args.out_dir}")


if __name__ == "__main__":
    main()
