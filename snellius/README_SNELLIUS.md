# Reproducing ThinkQE's main results (Tables 3 and 4) on Snellius

All commands run from the repo root (`~/Think_QE_IR2`), with `snellius/` inside it.

## One-time setup (login node)
    bash snellius/00_setup_env.sh            # env for R1-14B, OpenThinker2, Phi-4-reasoning
    bash snellius/00_setup_env.sh qwen3      # env for Qwen3-8B/14B (only needed for step 4)
    tmux                                     # so downloads survive disconnects
    bash snellius/01_download.sh             # BRIGHT data, MS MARCO index, 1.5B + 14B models
    sbatch snellius/02_index_bright.job      # BRIGHT Lucene indexes (CPU, ~minutes)

To use an existing uv environment in the repo's `.venv`, pass `--uv` as the first
argument to the script or job. Without the flag, the scripts activate Conda.

    bash snellius/01_download.sh --uv
    sbatch snellius/02_index_bright.job --uv
    sbatch snellius/bm25_rm3.job --uv
    sbatch snellius/run_thinkqe.job --uv dl19
    bash snellius/submit_runs.sh --uv deepseek-ai/DeepSeek-R1-Distill-Qwen-14B all

## Batched generation (TA-approved)
    git apply snellius/batching.patch       # once; adds --batch_generation and --seed (default path unchanged)
    BATCH=true bash snellius/submit_runs.sh <model> all        # SEED=1, 2, ... for repeat runs

## Evaluation logging (opt-in; retrieval results unchanged)
    EVAL_ARGS='--log_trajectory true --top_passages_format docids --top_passages_k 100' \
        BATCH=true bash snellius/submit_runs.sh <model> all
- `--log_trajectory true` writes `trajectory.jsonl` (one line per query; per round: `bm25_query`, `llm_input_docids`
  (what the LLM read, after the filter), `skipped_by_filter`, `prompt`, `responses`, `finish_reasons`,
  `completion_tokens`, `think_split_found`, `expansions`, `top_docids`/`top_scores` (top `--trajectory_top_k`, default 100))
  and `run_config.json` (arguments, git commit, package versions, Slurm job id). Rewritten after every round.
- `--top_passages_format docids` / `--top_passages_k N` shrink `*top-psgs.json` (default: full texts of all 1000 hits,
  which is ~25 GB per round on BrowseComp-Plus).
- `--quiet_log true` keeps the Slurm log small: no per-query prompts, reasoning traces, expansions or blacklisted
  passage texts (all in `trajectory.jsonl` when logging is on); one summary line per round instead.
  Recommended for BrowseComp-Plus: `EVAL_ARGS='--log_trajectory true --quiet_log true --top_passages_format docids --top_passages_k 100'`
- `EVAL_ARGS` does not change the output folder name (unlike `EXTRA`/`ETAG`).

## BrowseComp-Plus (extension)
Data: `Tevatron/browsecomp-plus` (queries, encrypted; decrypt with the dataset card's script into
`/scratch-shared/$USER/browsecomp-plus/decrypted.jsonl`) and `Tevatron/browsecomp-plus-corpus` (parquet, in
`/scratch-shared/$USER/browsecomp-plus-corpus/`). Then, once:
    python snellius/prepare_browsecomp.py          # login node, thinkqe_310 env -> .../browsecomp-plus/pyserini/
    sbatch snellius/index_browsecomp.job           # CPU, ~15 min: index (full text) + index_lean (docids only)
Run (dataset name `browsecomp`; 830 queries; metrics vs evidence qrels during the run, gold qrels at the end):
    EVAL_ARGS='--log_trajectory true --quiet_log true --top_passages_format docids --top_passages_k 100' \
        BATCH=true bash snellius/submit_runs.sh deepseek-ai/DeepSeek-R1-0528-Qwen3-8B browsecomp
    source snellius/common.sh; python snellius/check_trajectory.py $WORK/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0 --slurm_log thinkqe_<job>.out
Documents are long (BM25's top hits average ~370K characters, up to ~10M), so the job adds three options that leave
the results unchanged: `--index index_lean --text_index index` (search without loading every hit's stored text: same
ranking and scores, 14-170x faster), `--passage_text_depth 5` (texts in memory; deeper ones loaded on demand) and
`--fast_truncate true` (spaCy tokenizer on a prefix; same truncated text, avoids spaCy's 1M-character limit).
The decrypted queries, topics, qrels, outputs and logs are plain text of a benchmark that must stay off the web:
keep them on Snellius, never commit or upload them.

## Runs
1. Smoke test (~1 job):   `bash snellius/submit_runs.sh deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B dl19`
2. Main model (9 jobs):   `bash snellius/submit_runs.sh deepseek-ai/DeepSeek-R1-Distill-Qwen-14B all`
3. Check:                 `python snellius/collect_results.py`
4. Other models (download first with `bash snellius/01_download.sh <model>`), then
   `bash snellius/submit_runs.sh <model> all` for each of:
   Qwen/Qwen3-8B, Qwen/Qwen3-14B, open-thoughts/OpenThinker2-7B, microsoft/Phi-4-reasoning

## API models via the UvA LiteLLM proxy (extension)
`bash snellius/submit_runs.sh litellm/Qwen3.6 dl19` runs ThinkQE with generation on https://llmproxy.uva.nl
(`vllm_server/litellm_completion.py`); the job runs on a CPU node (genoa). Key: `api_token=...` in the repo's `.env`
(gitignored) or `$LITELLM_API_KEY`; it never appears in argv, logs or `run_config.json`.
Same defaults as the local runs: thinking on, temperature 0.7, top_p 1, 2 samples, prompt + output <= 32768 tokens.
Differences: `--no_thinking true` sends `enable_thinking=False` instead of the `</think>` prefill; the server returns
the reasoning separately and it is put back as `<reasoning>\n</think>\n\n<answer>`; one request per sample
(seed `seed*1000+i`), so the API's seed is best-effort, not bit-reproducible.
Every request spends proxy credits: smoke-test with `EXTRA='--num_interaction 1' ETAG=r1` and watch the
"LiteLLM usage so far" lines in the log. BrowseComp-Plus only with `THINKQE_ALLOW_API_BROWSECOMP=1` (see below).

## RAG answer evaluation (extension, BRIGHT StackExchange domains)
`snellius/rag_eval.py` asks an LLM to answer each BRIGHT query from the top-5 documents of a run's final round
and scores the answer against BRIGHT's `gold_answer` (the accepted StackExchange answer): Exact Match, token F1
(FlashRAG/SQuAD definitions), BERTScore F1 (roberta-large, raw and rescaled) and an LLM judge (BRIGHT's 0-100
"% of the reference content" rubric). Two answer prompts: `short` (FlashRAG default, answer only) and `long`
(BRIGHT's QA prompt, detailed answer). Answers: Qwen3.6, judge: gpt-oss-120b, both on the UvA proxy.
TREC DL has no reference answers, so it is not supported. One-time: `pip install bert-score==0.3.13` in
`thinkqe_qwen3` and download `FacebookAI/roberta-large` to `$HF_HOME` (login node; jobs run offline).

    sbatch snellius/rag_eval.job $WORK/outputs/{biology,earth_science,economics,psychology,robotics,stackoverflow,sustainable_living}_Qwen3.6__batched_s0
    python snellius/rag_eval.py summary $WORK/outputs/*_Qwen3.6__batched_s0      # table per domain + macro-average
    python snellius/rag_eval.py run <run_dir> --round 0 --limit 5                # pilot on the BM25 ranking

Baselines (same answer model, prompts and judge; pass the same run dirs):

    sbatch snellius/rag_eval.job <run dirs> -- --round 0    # BM25 top-5, no expansion  -> rag_eval_r0_k5/
    sbatch snellius/rag_eval.job <run dirs> -- --k 0        # closed book, no documents  -> rag_eval_closedbook/
    python snellius/rag_eval.py summary <run dirs> --sub rag_eval_closedbook       # or rag_eval_r0_k5

Outputs per run: `rag_eval_final_k5/` with prompts, answers (incl. reasoning), judge texts, `per_query.tsv`,
`metrics.json`. EM is ~0 by construction (gold answers are 80-250 words); F1, BERTScore and the judge carry
the signal. API responses are cached in `$WORK/api_cache/`, so reruns only send missing requests.

### BrowseComp-Plus RAG evaluation (Qwen3.6 answers, gpt-oss-120b judge, UvA proxy)
Approved for the UvA proxy (supervisor's approval); every API job needs `THINKQE_ALLOW_API_BROWSECOMP=1`, otherwise
`thinkqe.py` and `rag_eval.py` refuse BrowseComp-Plus. Run folders named `browsecomp_*` switch `rag_eval.py` to
BrowseComp's protocol: answer prompt with Explanation / Exact Answer / Confidence, BrowseComp's grader (correct yes/no
against the short gold answer), accuracy and calibration error as in BrowseComp-Plus, plus EM/F1/BERTScore of the
"Exact Answer" line and citation precision/recall. Documents: top 5, first 512 Qwen3 tokens each.

    export THINKQE_ALLOW_API_BROWSECOMP=1
    CHAIN=true BATCH=true EVAL_ARGS='--log_trajectory true --quiet_log true --top_passages_format docids --top_passages_k 100' \
        bash snellius/submit_runs.sh litellm/Qwen3.6 browsecomp                      # ThinkQE, Qwen3.6 backbone
    sbatch snellius/rag_eval_bc.job $WORK/outputs/browsecomp_Qwen3.6__batched_s0   # final top 5 | BM25 top 5 | closed book
    python snellius/rag_eval.py summary $WORK/outputs/browsecomp_Qwen3.6__batched_s0
`rag_eval_bc.job` runs the three conditions as parallel processes in one 16-core rome job (16 SBU/h): the work is
API calls, and genoa's minimum share is 24 cores per job (72 SBU/h for three jobs). The RAG step needs no retrieval,
so it can also run on an existing ThinkQE run with another backbone; we used the finished
`browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0` (expansions by DeepSeek-R1-0528-Qwen3-8B, answers by Qwen3.6). Its
round 0 is identical to the Qwen3.6 run's, so the cached BM25 and closed-book answers are reused. A Qwen3.6-backbone
ThinkQE run was stopped: during Nov 27–29 the proxy's Qwen3.6 backend (SURF willma) dropped connections and returned
502s for hours at a time (1.8–54 requests/h at concurrency 8; ~90/h when healthy).

## CoverageBench CRUX (extension: information coverage)
CoverageBench (arXiv 2603.20034, `hltcoe/coveragebench`, Apache-2.0) links each topic's nuggets (sub-questions) to the
documents that support them, so a ranking can be scored on *coverage*: alpha-nDCG@20 and subtopic recall@20, besides
nDCG@20. We use its CRUX part: MultiNews (100 topics) and DUC04 (50), report-style requests over one 565K-passage
news corpus (`DylanJHJ/crux-mds-corpus`). Once (login node, then a ~1 min CPU job):
    bash snellius/prepare_crux.sh            # -> coveragebench/data/ (corpus, topics, nugget qrels, nuggets, paper runs)
    sbatch snellius/index_crux.job           # Lucene index + BM25 check: reproduces the paper's BM25 run exactly
Run and evaluate (dataset names `crux_multinews`, `crux_duc04`; detected by "coveragebench" in --topics):
    CHAIN=true BATCH=true EVAL_ARGS='--log_trajectory true --top_passages_format docids --top_passages_k 100' \
        bash snellius/submit_runs.sh litellm/Qwen3.6 crux_multinews crux_duc04
    python snellius/coverage_eval.py rounds $WORK/outputs/crux_*_Qwen3.6__batched_s0   # per round + paper baselines
Metrics (`utils/coverage_metrics.py`) reproduce all numbers the paper reports for its released runs. nDCG is binary
(relevant = supports >= 1 nugget); alpha = 0.5. Upstream swaps the two `rank1_qwen3.run` files; `prepare_crux.sh` fixes it.

### CoverageBench CAsT 2020
25 information needs (CAsT 2020 topic descriptions), ~6 nuggets each: the retained conversation turns (manually
rewritten utterance + canonical result passage). Collection: MS MARCO passages + TREC CAR paragraphs (38.4M), searched
with Pyserini's prebuilt `cast2019` BM25 index, which `prepare_cast.sh` unpacks into `$WORK/indexes/cast2019` (21 GB).
The paper's runs are JSON upstream and are converted to TREC runs; `coverage_eval.py` reproduces its BM25 and Qwen3-8B
numbers exactly (reranker runs within 0.03, probably tie order).
    bash snellius/prepare_cast.sh                       # login node: topics, nugget qrels, nuggets, paper runs, index
    CHAIN=true BATCH=true EVAL_ARGS='--log_trajectory true --top_passages_format docids --top_passages_k 100' \
        bash snellius/submit_runs.sh litellm/Qwen3.6 cast2020
    sbatch snellius/crux_rag_eval.job $WORK/outputs/cast2020_Qwen3.6__batched_s0   # RAG: coverage only (no reference report)

### CRUX RAG report evaluation (Qwen3.6 reports, gpt-oss-120b judge, UvA proxy)
`snellius/crux_rag_eval.py` follows CRUX (arXiv 2506.20051, github.com/DylanJoo/crux): Qwen3.6 writes a ~300-word
report from the request and the top-20 passages (CRUX's report prompt), and gpt-oss-120b rates per sub-question
whether the report answers it (CRUX's 0-5 answerability prompt). Coverage = share of the answerable sub-questions
(those in the nugget qrels) rated >= 3, as in CRUX. The report is also compared with CRUX's reference report
(`DylanJHJ/crux`, downloaded by `prepare_crux.sh` into `coveragebench/data/reports/`): ROUGE-1/2/L, token F1,
BERTScore and BRIGHT's "% of the reference content" judge. One-time: `pip install rouge-score==0.1.2` in `thinkqe_qwen3`.
The job runs four conditions per run folder: closed book, BM25 top-20, ThinkQE top-20 and the reference report itself
(upper bound; also gives our judge's agreement with the CRUX authors' Llama-3.3-70B ratings).

    sbatch snellius/crux_rag_eval.job $WORK/outputs/crux_{multinews,duc04}_Qwen3.6__batched_s0 [-- --limit 5]
    python snellius/crux_rag_eval.py summary $WORK/outputs/crux_{multinews,duc04}_Qwen3.6__batched_s0

Monitor: `squeue -u $USER`; logs are `thinkqe_tqe_<dataset>_<model>_<jobid>.out` in the repo root.
Outputs: `/scratch-shared/$USER/thinkqe/outputs/<dataset>_<model>/` (cleaned after ~14 days unused; copy what you keep).

Expect small differences from the paper: generation samples at temperature 0.7 with no fixed seed.
