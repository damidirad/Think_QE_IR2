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
"LiteLLM usage so far" lines in the log. Refuses BrowseComp-Plus (its data must stay off the web).

### Retry and resume a LiteLLM job

HTTP 502 and 504 retry the failed generation sample until it succeeds or the
job ends. The default cooldown is five seconds between API requests, including
successful requests and retries. The cooldown applies within each job.
`THINKQE_API_RETRY_DELAY` changes the cooldown, and a longer server-provided
`Retry-After` delay takes precedence. Other transient errors use
`THINKQE_API_MAX_RETRIES` (eight retries by default). For proxy load, set
`THINKQE_API_CONCURRENCY=1`. The Slurm wall-time still applies.

Each successful sample is saved immediately to `generation_checkpoint.sqlite3`
in the output directory. Resubmit an interrupted run with `--resume` and the
same strategy, datasets, `EXTRA`, `ETAG`, `SEED`, and `BATCH`. Retry, concurrency,
and logging options can change. For example, to retry the ranking run for
biology:

```bash
THINKQE_API_CONCURRENCY=1 BATCH=false SEED=0 ETAG=j080-r3 \
EXTRA='--num_interaction 3 --stopping-threshold 0.80' \
EVAL_ARGS='--quiet_log true --log_trajectory true --top_passages_format docids --top_passages_k 20' \
bash snellius/submit_runs.sh --uv --resume --early-stopping ranking-convergence litellm/Qwen3.6 biology
```

The runner rebuilds local retrieval and stopping state using the saved samples.
Only missing generations go to LiteLLM. A run without an existing checkpoint
starts with zero saved samples. A launch without `--resume` starts a fresh
checkpoint for that output directory.

## AdaThinkQE early stopping

Pass `--early-stopping` before the model in the usual launcher. Ranking convergence
and lexical gain support both LiteLLM and local vLLM generation. BRIGHT semantic
novelty uses prebuilt vectors on CPU and also supports both generation backends.
For DL19/DL20, semantic novelty uses LiteLLM and one GPU for on-demand Qwen
embeddings. `all` runs DL19, DL20 and all seven BRIGHT domains.
Omit `--uv` to use the usual Conda environment, except local Qwen3.6, which selects
its dedicated environment automatically.

For local generation with the checkpoint behind UvA's Qwen3.6 alias, pass
`Qwen/Qwen3.6-27B-FP8`. Snellius uses one H100 and the dedicated environment at
`$WORK/qwen36-vllm` (vLLM 0.31.0). The job reads the model offline from
`$WORK/hf_cache`. Use `BATCH=true` to batch generation across active queries.
Set the split marker to `</think>` to handle either whitespace style in raw local
generations, for example `EXTRA='--think_split "</think>"'`.
The CUDA JIT toolchain in this environment uses CUDA 13.0 to match PyTorch's
runtime headers. If rebuilding it, pin `nvidia-cuda-nvcc==13.0.88`,
`nvidia-cuda-crt==13.0.88`, `nvidia-nvvm==13.0.88`, and `nvidia-cuda-cccl==13.0.85`.

Local vLLM runs with `--log_trajectory true` also support `--resume`. Reuse the
same run directory and settings. The runner replays saved generation rounds and
loads vLLM only if it reaches a round with missing responses. If retrieval
failed after generation was saved, the recovered trajectory retains the exact
responses and marks any missing engine metadata.

The Python environment needs the same spaCy model as ThinkQE
(`python -m spacy download en_core_web_sm`).

For BRIGHT semantic novelty, install the published FAISS indexes on the login node:

```bash
python snellius/download_bright_embeddings.py
```

The installer verifies the archive checksums and extracts each split under
`$WORK/bright_embeddings/reason-embed-qwen3-4b-0928`. Set `BRIGHT_EMBEDDING_ROOT`
if the indexes live elsewhere. The job reads their passage vectors by ID and
continues to use BM25 for retrieval. The vectors were produced with
`hanhainebula/reason-embed-qwen3-4b-0928`. Semantic novelty compares passages,
so it uses the vectors directly without embedding queries or loading that checkpoint.

For DL19/DL20 semantic novelty, cache the on-demand model on the login node:

```bash
bash snellius/setup_qwen_embeddings.sh --uv
```

The setup puts the checkpoint in the shared Hugging Face cache. For uv, it also
installs Transformers 4.51.3 in a separate scratch directory used by semantic
jobs, preserving the Transformers version in the repository environment.
Without `--uv`, use the `thinkqe_qwen3` Conda environment with Transformers ≥ 4.51.

```bash
bash snellius/submit_runs.sh --uv --early-stopping ranking-convergence litellm/Qwen3.6 all
bash snellius/submit_runs.sh --uv --early-stopping semantic-novelty litellm/Qwen3.6 all
bash snellius/submit_runs.sh --uv --early-stopping lexical-information-gain litellm/Qwen3.6 all
```

| Strategy | Per-query score and default stopping threshold |
| --- | --- |
| `ranking-convergence` | Jaccard similarity of the latest and previous top 10 document ID sets. Stop at ≥ 0.80. |
| `semantic-novelty` | For each previously unseen document in the latest top 10, compute one minus its highest cosine similarity to any document in that query's earlier top 10s, including BM25 round 0. Stop when the mean is ≤ 0.15. No new documents gives 0. New documents with an empty history continue. |
| `lexical-information-gain` | Fraction of BM25 IDF weight in the current round's unique expansion terms that is new to the query. Combine all samples from the round and compare against the original query plus every earlier expansion, even with `--accumulate false`. Use Lucene's English analyzer and `contents` document frequencies. Terms absent from the index contribute zero, and zero total weight gives a score of 0. Stop at ≤ 0.10. |

The ranking and semantic policies use retrieval results before feedback passage
filtering. Decisions follow retrieval, starting after the first expansion. The
cap is three expansion rounds. At the cap the reason is `round_limit` and no
additional signal is computed. The thresholds are initial experiment settings.
Override one with, for example, `EXTRA='--stopping-threshold 0.9' ETAG=j90`.

On-demand semantic novelty loads [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
from the local cache on the allocated GPU. The policy embeds up to the first
8,000 characters of each document and caches vectors by document ID within the
run. To use another Qwen3 embedding checkpoint, cache it with the setup script
and pass its Hugging Face model ID or local directory via `--embedding-model`
in `EXTRA`.

Adaptive outputs are tagged `__ada-<strategy>_s<seed>` (plus any `ETAG` or batch tag).
Each round's TREC file includes stopped queries' last rankings. Only active
queries appear in that round's response files and generation traces.
`final_result_retrieval.trec` and its metrics contain each query's final ranking.
`adaptive_summary.json` records completion, per-query scores and stop reasons,
and the mean number of expansion rounds.

Monitor: `squeue -u $USER`; logs are `thinkqe_tqe_<dataset>_<model>_<jobid>.out` in the repo root.
Outputs: `/scratch-shared/$USER/thinkqe/outputs/<dataset>_<model>/` (cleaned after ~14 days unused; copy what you keep).

Expect small differences from the paper: generation samples at temperature 0.7 with no fixed seed.
