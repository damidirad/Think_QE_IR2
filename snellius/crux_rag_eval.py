"""RAG report evaluation on CoverageBench CRUX (MultiNews, DUC04) and CAsT 2020, following CRUX (Ju et al. 2025, arXiv 2506.20051;
github.com/DylanJoo/crux; data DylanJHJ/crux, Apache-2.0).

Report request + top-k passages of a ranking -> a ~300-word report by an LLM on the LiteLLM proxy (Qwen3.6) -> scored
  (1) CRUX coverage: a judge (gpt-oss-120b) rates for every sub-question whether it can be answered from the report
      (CRUX's 0-5 answerability prompt); coverage = share of the *answerable* sub-questions (those supported by at
      least one gold passage, i.e. present in the nugget qrels) rated >= tau = 3, as in CRUX's llm_prejudge.
  (2) against CRUX's reference ("oracle ground-truth") report: ROUGE-1/2/L, token F1, BERTScore, and BRIGHT's
      "% of the reference content" judge (same judge prompt as snellius/rag_eval.py).

    python snellius/crux_rag_eval.py run <crux run_dir> [--k 20] [--round -1] [--limit N] [--stages ...]
    python snellius/crux_rag_eval.py run <crux run_dir> --k 0          # closed book (no documents)
    python snellius/crux_rag_eval.py run <crux run_dir> --oracle       # CRUX's reference report itself (upper bound)
    python snellius/crux_rag_eval.py summary <crux run_dir> [...]       # all conditions found, per dataset

Prompts:
  report  closed book: CRUX's report-generation template (scripts/reportgen.sh), verbatim:
          "Instruction: {request}\\nWrite a 300 words report as response.\\n\\nResponse: ".
          With documents: the same, with "using the provided documents as references (some of which might be
          irrelevant)" (wording of CRUX's commented ALCE-style instruction in augmentation/prompts.py) and the passages
          as "Document [i]: text" before "Response: ".
  rating  CRUX's answerability prompt (augmentation/prompts.py, prompt_rating_gen + guideline), verbatim; the rating
          is the first integer in the judge's answer (CRUX's parser; none -> -1, counted as 0 like CRUX's max with 0).
Answer model: Qwen3.6, thinking on, temperature 0.6, top_p 0.95, seed 0 (as rag_eval.py). Judge: gpt-oss-120b,
temperature 0 (CRUX samples its Llama judge at 0.5-0.7; we use greedy for a deterministic judge).
Differences from CRUX: our judge is gpt-oss-120b, not Llama-3.x-70B; the --oracle condition re-judges the reference
report with our judge (and reports agreement with the CRUX authors' Llama-3.3-70B ratings of it); CRUX's
normalized density is not computed.

CAsT 2020 (snellius/prepare_cast.sh): sub-questions = the retained turns' manually rewritten utterances; there is no
reference report, so only coverage is computed, and --oracle writes the report from the turns' canonical result passages
(CRUX's "oracle passages" upper bound) instead of judging a reference report. Passages come from the prebuilt cast2019
index.

Outputs in <run_dir>/crux_rag_<closedbook | oracle | final_k<k> | r<N>_k<k>>[_lim<N>]/:
  prompts_report.jsonl, answers_report.jsonl, judge_report.jsonl, per_query.tsv, metrics.json
API responses are cached (vllm_server/litellm_completion.py), so re-running a stage costs nothing.
"""
import argparse
import glob
import json
import os
import re
import statistics as st
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "snellius"))
from utils.common import load_jsonl, save_json, save_jsonl  # noqa: E402
from rag_eval import (bertscore, final_round, judge_messages, load_ranking, make_api, parse_score,  # noqa: E402
                      token_f1)

D = os.path.join(REPO, "coveragebench/data")
DATASETS = ["crux_multinews", "crux_duc04", "cast2020"]
TAU = 3
MAX_DOC_WORDS = 400    # CRUX passages are ~100 words (median 96); the cap only guards rare long ones


# ---------------------------------------------------------------- data
def detect_dataset(run_dir):
    name = os.path.basename(os.path.normpath(run_dir))
    for ds in DATASETS:
        if name.startswith(ds + "_"):
            return ds
    raise SystemExit(f"Not a CRUX/CAsT run folder (crux_multinews_* / crux_duc04_* / cast2020_*): {name}")


def load_topics(ds):
    out = {}
    for line in open(f"{D}/pyserini_queries/{ds}.tsv", encoding="utf-8"):
        if line.strip():
            qid, text = line.rstrip("\n").split("\t", 1)
            out[qid] = text.strip()
    return out


def clean_question(q):
    """CRUX evaluation/llm_judge/utils.py replace_tags (tag 'q'): drop <q> tags and a leading "N." number."""
    q = re.sub(r"\<q\>|\<\/q\>", "\n", q)
    q = re.sub(r"\n+", "\n", q)
    q = re.sub(r"^(\d+)*\.", "", q)
    return q.strip()


def load_cast(ds):
    """CAsT 2020 nuggets: per topic the retained turns (nugget id "<topic>_<turn>", rewritten utterance, canonical
    result passage)."""
    out = {}
    for t in json.load(open(f"{D}/nuggets/{ds}.json")):
        out[str(t["number"])] = [(f'{t["number"]}_{x["number"]}', x["manual_rewritten_utterance"].strip(),
                                  x["manual_canonical_result_id"]) for x in t["turn"]]
    return out


def load_subquestions(ds):
    if ds == "cast2020":
        return {q: [u for _, u, _ in turns] for q, turns in load_cast(ds).items()}
    return {r["id"]: [clean_question(q) for q in r["subquestions"]] for r in map(json.loads, open(f"{D}/nuggets/{ds}.jsonl"))}


def load_answerable(ds):
    """Sub-questions (0-based) supported by at least one gold passage: nugget qrels "qid nugget docid 1", nugget =
    1-based index (CRUX) or "<topic>_<turn>" (CAsT, mapped to the turn's position)."""
    pos = {q: {nid: i for i, (nid, _, _) in enumerate(turns)} for q, turns in load_cast(ds).items()} \
        if ds == "cast2020" else None
    out = {}
    for line in open(f"{D}/nugget_qrels/{ds}.qrels"):
        qid, nugget, _docid, rel = line.split()
        if int(rel) > 0:
            out.setdefault(qid, set()).add(pos[qid][nugget] if pos else int(nugget) - 1)
    return out


def load_reports(ds):
    if ds == "cast2020":   # CAsT has no reference report
        return {}
    path = f"{D}/reports/{ds}.jsonl"
    if not os.path.exists(path):
        raise SystemExit(f"{path} missing: run the report step of snellius/prepare_crux.sh")
    return {r["id"]: r["contents"] for r in map(json.loads, open(path, encoding="utf-8"))}


def load_report_ratings(ds):
    path = f"{D}/report_ratings/{ds}.jsonl"
    return {r["id"]: r["rating"] for r in map(json.loads, open(path))} if os.path.exists(path) else {}


def load_passages(docids, ds=None):
    docs = {}
    if ds == "cast2020" and docids:   # Pyserini's prebuilt cast2019 index, unpacked by snellius/prepare_cast.sh
        from pyserini.search.lucene import LuceneSearcher
        searcher = LuceneSearcher(os.environ.get("CAST_INDEX",
                                                 f"/scratch-shared/{os.environ.get('USER', '')}/thinkqe/indexes/cast2019"))
        for d in docids:
            doc = searcher.doc(d)
            if doc is not None:
                raw = doc.raw()
                try:
                    docs[d] = json.loads(raw)["contents"]
                except (ValueError, KeyError, TypeError):
                    docs[d] = doc.contents() or raw
        missing = docids - docs.keys()
        if missing:
            raise SystemExit(f"{len(missing)} docids not in cast2019, e.g. {sorted(missing)[:3]}")
        return docs
    for path in sorted(glob.glob(f"{D}/pyserini_corpus/crux/*.jsonl")):
        with open(path, encoding="utf-8") as fp:
            for line in fp:
                rec = json.loads(line)
                if rec["id"] in docids:
                    docs[rec["id"]] = rec["contents"]
    missing = docids - docs.keys()
    if missing:
        raise SystemExit(f"{len(missing)} retrieved docids not in the corpus, e.g. {sorted(missing)[:3]}")
    return docs


def truncate_words(text, n=MAX_DOC_WORDS):
    words = text.split()
    return text.strip() if len(words) <= n else " ".join(words[:n])


# ---------------------------------------------------------------- prompts (CRUX)
def report_messages(request, docs):
    if not docs:   # CRUX scripts/reportgen.sh --template, verbatim
        content = f"Instruction: {request}\nWrite a 300 words report as response.\n\nResponse: "
    else:
        refs = "".join(f"Document [{i + 1}]: {d}\n" for i, d in enumerate(docs))
        content = (f"Instruction: {request}\nWrite a 300 words report as response, using the provided documents as "
                   f"references (some of which might be irrelevant).\n\n{refs}\nResponse: ")
    return [{"role": "user", "content": content}]


# CRUX augmentation/prompts.py (prompt_rating_gen, instruction_rating, guideline), verbatim
RATING_GUIDELINE = ("- 5: The context is highly relevant, complete, and accurate.\n"
                    "- 4: The context is mostly relevant and complete but may have minor gaps or inaccuracies.\n"
                    "- 3: The context is partially relevant and complete, with noticeable gaps or inaccuracies.\n"
                    "- 2: The context has limited relevance and completeness, with significant gaps or inaccuracies.\n"
                    "- 1: The context is minimally relevant or complete, with substantial shortcomings.\n"
                    "- 0: The context is not relevant or complete at all.")
RATING_INSTRUCTION = ("Determine whether the question can be answered based on the provided context? Rate the context "
                      "with on a scale from 0 to 5 according to the guideline below. Do not write anything except the "
                      "rating.")


def rating_messages(question, context):
    prompt = (f"Instruction: {RATING_INSTRUCTION}\n\nGuideline:\n{RATING_GUIDELINE}\n\nQuestion: {question}\n\n"
              f"Context: {context}\n\nRating:")
    return [{"role": "user", "content": prompt}]


def parse_rating(text):
    """CRUX evaluation/llm_judge: first integer of the output, -1 if none."""
    return int(re.findall(r"\d|-\d", (text or "") + "-1")[0])


# ---------------------------------------------------------------- stages
def stage_build(args, out, ds):
    topics, subq, answerable, refs = load_topics(ds), load_subquestions(ds), load_answerable(ds), load_reports(ds)
    qids = [q for q in topics if q in subq and (q in refs or ds == "cast2020")]
    if len(qids) != len(topics):
        print(f"WARNING: {len(topics) - len(qids)} topics without sub-questions or reference report")
    if args.oracle and ds == "cast2020":   # CRUX "oracle passages": the turns' canonical result passages
        rnd, ranking = None, {q: list(dict.fromkeys(c for _, _, c in load_cast(ds)[q])) for q in qids}
    elif args.oracle or args.k == 0:
        rnd, ranking = None, {q: [] for q in qids}
    else:
        rnd = final_round(args.run_dir) if args.round < 0 else args.round
        ranking = load_ranking(args.run_dir, rnd, args.k)
        qids = [q for q in qids if q in ranking]
    if args.limit:
        qids = qids[:args.limit]
    docs = load_passages({d for q in qids for d in ranking[q]}, ds)
    rows = [{"query_id": q, "round": rnd, "docids": ranking[q], "request": topics[q], "reference": refs.get(q),
             "subquestions": subq[q], "answerable": sorted(answerable.get(q, ())),
             "messages": report_messages(topics[q], [truncate_words(docs[d]) for d in ranking[q]])} for q in qids]
    save_jsonl(rows, f"{out}/prompts_report.jsonl")
    cond = ("oracle (canonical passages)" if ds == "cast2020" else "oracle (reference report)") if args.oracle else "closed book" if args.k == 0 else f"round {rnd}, top-{args.k}"
    print(f"build: {ds}, {cond}, {len(rows)} topics -> prompts_report.jsonl")


def stage_answer(args, out):
    prompts = load_jsonl(f"{out}/prompts_report.jsonl")
    if args.oracle and prompts[0]["reference"] is not None:   # CRUX: the reference report is the "answer"
        rows = [{"query_id": p["query_id"], "answer": p["reference"], "reasoning": "", "finish_reason": "reference",
                 "prompt_tokens": 0, "completion_tokens": 0, "truncated": False, "empty": False} for p in prompts]
    else:
        api = make_api(args.answer_model, args, args.seed)
        api.completion_chat_batch([p["messages"] for p in prompts], n=1, temperature=args.temperature,
                                  top_p=args.top_p, max_tokens=args.max_tokens)
        rows = []
        for p, meta in zip(prompts, api.last_meta):
            answer = meta["content"][0].strip()
            rows.append({"query_id": p["query_id"], "answer": answer, "reasoning": meta["reasoning"][0],
                         "finish_reason": meta["finish_reasons"][0], "prompt_tokens": meta["prompt_tokens"],
                         "completion_tokens": meta["completion_tokens"][0],
                         "truncated": meta["finish_reasons"][0] == "length", "empty": not answer})
    save_jsonl(rows, f"{out}/answers_report.jsonl")
    print(f"answer: {len(rows)} reports, {sum(r['empty'] for r in rows)} empty, "
          f"{sum(r['truncated'] for r in rows)} cut off at max_tokens")


def stage_judge(args, out):
    prompts = {p["query_id"]: p for p in load_jsonl(f"{out}/prompts_report.jsonl")}
    answers = load_jsonl(f"{out}/answers_report.jsonl")
    todo = [a for a in answers if not a["empty"]]   # an empty report answers nothing: ratings 0, no call
    api = make_api(args.judge_model, args, 0)
    # (1) CRUX answerability: one call per (report, sub-question)
    pairs = [(a["query_id"], i, q) for a in todo for i, q in enumerate(prompts[a["query_id"]]["subquestions"])]
    reports = {a["query_id"]: a["answer"] for a in answers}
    api.completion_chat_batch([rating_messages(q, reports[qid]) for qid, _, q in pairs], n=1, temperature=0, top_p=1,
                              max_tokens=args.judge_max_tokens)
    rated = {}
    for (qid, i, _), meta in zip(pairs, api.last_meta):
        rated[(qid, i)] = (meta["content"][0], meta["finish_reasons"][0])
    # (2) BRIGHT's reference-coverage judge, one call per report (only where a reference report exists)
    todo_ref = [a for a in todo if prompts[a["query_id"]]["reference"] is not None]
    ref_judged = {}
    if todo_ref:
        api.completion_chat_batch([judge_messages(prompts[a["query_id"]]["request"], a["answer"],
                                                  prompts[a["query_id"]]["reference"]) for a in todo_ref],
                                  n=1, temperature=0, top_p=1, max_tokens=args.judge_max_tokens)
        ref_judged = {a["query_id"]: meta for a, meta in zip(todo_ref, api.last_meta)}
    rows = []
    for a in answers:
        qid, n = a["query_id"], len(prompts[a["query_id"]]["subquestions"])
        texts = [rated.get((qid, i), ("", "blank-report"))[0] for i in range(n)]
        meta = ref_judged.get(qid)
        rows.append({"query_id": qid,
                     "ratings": [parse_rating(t) if (qid, i) in rated else 0 for i, t in enumerate(texts)],
                     "rating_texts": texts,
                     "rating_finish_reasons": [rated.get((qid, i), ("", "blank-report"))[1] for i in range(n)],
                     "ref_score": parse_score(meta["content"][0]) if meta else
                     (0.0 if prompts[qid]["reference"] is not None else None),
                     "ref_judge_text": meta["content"][0] if meta else ""})
    save_jsonl(rows, f"{out}/judge_report.jsonl")
    n_unparsable = sum(r < 0 for row in rows for r in row["ratings"])
    print(f"judge: {len(pairs)} sub-question ratings ({n_unparsable} unparsable), {len(ref_judged)} reference judgements "
          f"({sum(r['ref_score'] is None for r in rows if r['query_id'] in ref_judged)} unparsable)")


def stage_score(args, out, ds):
    from rouge_score import rouge_scorer
    prompts = {p["query_id"]: p for p in load_jsonl(f"{out}/prompts_report.jsonl")}
    answers = load_jsonl(f"{out}/answers_report.jsonl")
    judges = {j["query_id"]: j for j in load_jsonl(f"{out}/judge_report.jsonl")}
    llama = load_report_ratings(ds)
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    preds = [a["answer"] for a in answers]
    golds = [prompts[a["query_id"]]["reference"] for a in answers]
    has_ref = all(g is not None for g in golds)
    braw, bres = bertscore(preds, golds) if has_ref else ([None] * len(preds), [None] * len(preds))
    per, agree = [], []
    for a, p, g, br, bs in zip(answers, preds, golds, braw, bres):
        qid = a["query_id"]
        r = [max(x, 0) for x in judges[qid]["ratings"]]   # CRUX: max with a zero row, so -1 counts as 0
        ans = prompts[qid]["answerable"]
        rg = scorer.score(g, p) if has_ref else None
        row = {"query_id": qid,
               "coverage": (sum(r[i] >= TAU for i in ans) / len(ans)) if ans else None,
               "coverage_all": sum(x >= TAU for x in r) / len(r),
               "mean_rating": st.mean(r),
               "rouge1": rg["rouge1"].fmeasure if rg else None, "rouge2": rg["rouge2"].fmeasure if rg else None,
               "rougeL": rg["rougeL"].fmeasure if rg else None, "f1": token_f1(p, g) if has_ref else None,
               "bertscore_f1": bs, "bertscore_f1_raw": br,
               "ref_judge": judges[qid]["ref_score"], "words": len(p.split()),
               "n_answerable": len(ans), "empty": int(a["empty"]), "truncated": int(a["truncated"])}
        if args.oracle and qid in llama:   # agreement of our judge with the CRUX authors' judge on the same report
            lr = llama[qid][:len(r)]
            agree += [(x >= TAU) == (y >= TAU) for x, y in zip(r, lr)]
            row["coverage_llama"] = (sum(lr[i] >= TAU for i in ans) / len(ans)) if ans else None
        per.append(row)

    def mean(key, scale=1.0):
        v = [x[key] for x in per if x.get(key) is not None]
        return scale * st.mean(v) if v else None
    m = {"n": len(per), "coverage": mean("coverage", 100), "coverage_all": mean("coverage_all", 100),
         "mean_rating": mean("mean_rating"), "rouge1": mean("rouge1", 100), "rouge2": mean("rouge2", 100),
         "rougeL": mean("rougeL", 100), "f1": mean("f1", 100), "bertscore_f1": mean("bertscore_f1", 100),
         "bertscore_f1_raw": mean("bertscore_f1_raw", 100), "ref_judge": mean("ref_judge"),
         "mean_words": mean("words"),
         "mean_reference_words": st.mean(len(g.split()) for g in golds) if has_ref else None,
         "empty": sum(x["empty"] for x in per), "truncated": sum(x["truncated"] for x in per),
         "unparsable_ratings": sum(r < 0 for j in judges.values() for r in j["ratings"]),
         "unparsable_ref_judge": sum(x["ref_judge"] is None for x in per) if has_ref else None}
    if agree:
        m["coverage_llama"] = mean("coverage_llama", 100)
        m["agreement_with_llama_at_tau"] = 100 * st.mean(agree)
    metrics = {"dataset": ds, "run_dir": os.path.abspath(args.run_dir), "condition": os.path.basename(out),
               "k": len(next(iter(prompts.values()))["docids"]) if args.oracle else args.k, "round": next(iter(prompts.values()))["round"], "tau": TAU,
               "answer_model": "reference" if (args.oracle and has_ref) else args.answer_model, "judge_model": args.judge_model,
               "report": m}
    save_json(metrics, f"{out}/metrics.json")
    keys = list(per[0].keys())
    with open(f"{out}/per_query.tsv", "w") as fp:
        fp.write("\t".join(keys) + "\n")
        for x in per:
            fp.write("\t".join("" if x.get(k) is None else (f"{x[k]:.4f}" if isinstance(x[k], float) else str(x[k]))
                               for k in keys) + "\n")
    print(json.dumps(m, indent=1))


COLS = [("coverage", "Cover"), ("coverage_all", "CovAll"), ("mean_rating", "Rating"), ("rouge1", "R-1"),
        ("rouge2", "R-2"), ("rougeL", "R-L"), ("f1", "F1"), ("bertscore_f1_raw", "BERTraw"), ("ref_judge", "RefJdg"),
        ("mean_words", "Words")]


def summary(run_dirs):
    rows = []
    for rd in run_dirs:
        for path in sorted(glob.glob(f"{rd}/crux_rag_*/metrics.json")):
            rows.append(json.load(open(path)))
    if not rows:
        raise SystemExit("No crux_rag_*/metrics.json found")
    order = {"closedbook": 0, "r0": 1, "final": 2, "oracle": 3}
    for ds in DATASETS:
        sel = sorted((r for r in rows if r["dataset"] == ds),
                     key=lambda r: order.get(r["condition"].split("_")[2], 9) if r["condition"].count("_") >= 2 else 9)
        if not sel:
            continue
        print(f"\n== {ds} (coverage at tau={TAU} over answerable sub-questions, ROUGE/F1/BERTScore x100 vs the "
              f"reference report, RefJdg 0-100)")
        print(f"{'condition':28s} {'n':>4s} " + " ".join(f"{h:>7s}" for _, h in COLS))
        for r in sel:
            m = r["report"]
            print(f"{r['condition']:28s} {m['n']:4d} " +
                  " ".join(f"{m[k]:7.1f}" if m.get(k) is not None else f"{'-':>7s}" for k, _ in COLS) +
                  (f"   (Llama coverage {m['coverage_llama']:.1f}, agreement {m['agreement_with_llama_at_tau']:.1f}%)"
                   if m.get("coverage_llama") is not None else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("run_dir")
    r.add_argument("--stages", default="build,answer,judge,score")
    r.add_argument("--k", type=int, default=20, help="passages per report (0 = closed book)")
    r.add_argument("--round", type=int, default=-1, help="ranking round (-1 = final round, 0 = BM25)")
    r.add_argument("--oracle", action="store_true", help="judge CRUX's reference report itself (upper bound)")
    r.add_argument("--limit", type=int, default=0, help="first N topics only (pilot)")
    r.add_argument("--answer_model", default="Qwen3.6")
    r.add_argument("--judge_model", default="gpt-oss-120b")
    r.add_argument("--api_base", default="https://llmproxy.uva.nl/v1")
    r.add_argument("--temperature", type=float, default=0.6)
    r.add_argument("--top_p", type=float, default=0.95)
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--max_tokens", type=int, default=32768)
    r.add_argument("--judge_max_tokens", type=int, default=8192)
    s = sp.add_parser("summary")
    s.add_argument("run_dirs", nargs="+")
    args = ap.parse_args()

    if args.cmd == "summary":
        return summary(args.run_dirs)
    ds = detect_dataset(args.run_dir)
    tag = ("oracle" if args.oracle else "closedbook" if args.k == 0 else
           ("final" if args.round < 0 else f"r{args.round}") + f"_k{args.k}")
    out = os.path.join(args.run_dir, f"crux_rag_{tag}" + (f"_lim{args.limit}" if args.limit else ""))
    os.makedirs(out, exist_ok=True)
    stages = args.stages.split(",")
    if "build" in stages:
        stage_build(args, out, ds)
    if "answer" in stages:
        stage_answer(args, out)
    if "judge" in stages:
        stage_judge(args, out)
    if "score" in stages:
        stage_score(args, out, ds)
    print(f"outputs: {out}")


if __name__ == "__main__":
    main()
