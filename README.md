# ThinkQE reproduction

Code to reproduce the reproduction part of our submission: ThinkQE's main results on TREC DL19, DL20 and seven BRIGHT domains with five reasoning backbones and three seeds, the component ablations, the λ sweep, the BM25+RM3 baseline and all significance tests.

ThinkQE is by Lei, Shen and Yates (Findings of EMNLP 2025). This package starts from their code ([github.com/Yibin-Lei/Think_QE](https://github.com/Yibin-Lei/Think_QE), commit `bd4a643`) and keeps its retrieval and prompting unchanged. We added:

- `--batch_generation true`: all queries of a round go to vLLM in one call instead of one call per query, with the same prompts and sampling settings.
- `--seed`: vLLM engine seed, so that runs can be repeated with seeds 0, 1 and 2.
- `--think_split`: the string after which the answer starts. The default is the original `"</think>\n"`. Phi-4-reasoning needs `"</think>"`.
- Optional logging (`--log_trajectory`, `--quiet_log`, `--top_passages_format`), which does not change results.
- `scripts/`: portable run scripts and the analysis scripts behind every number in Sections 3 and 4.

## Requirements

- Linux, conda, Java 11 (installed into the environment by `setup_env.sh`).
- One GPU with at least 80 GB for the 14B models with the 32k context the code requests. vLLM splits the model over all visible GPUs, so 2× 40 GB also works.
- Disk for the model weights (about 30 GB per 14B model) and the MS MARCO and BRIGHT indexes.
- Cost: with batched generation, DeepSeek-R1-Distill-Qwen-14B needs about 2.3 GPU-hours on one H100 per seed for all nine datasets (846 queries).

## 1. Setup

```bash
bash scripts/setup_env.sh            # env thinkqe_main: R1-Distill-Qwen-14B, OpenThinker2-7B, Phi-4-reasoning (vLLM 0.7.3)
bash scripts/setup_env.sh qwen3      # env thinkqe_qwen3: Qwen3-8B and Qwen3-14B need a newer vLLM (0.8.5)
conda activate thinkqe_main

export BRIGHT_REVISION=3066d29c9651a576c8aba4832d249807b181ecae   # pins the BRIGHT judgments we used, see "Known differences"
bash scripts/download.sh                                  # data + DeepSeek-R1-Distill-Qwen-14B
bash scripts/download.sh Qwen/Qwen3-8B Qwen/Qwen3-14B open-thoughts/OpenThinker2-7B microsoft/Phi-4-reasoning
bash scripts/index_bright.sh                              # BRIGHT Lucene indexes (CPU)
```

`env/requirements_*.txt` lists the exact package versions of both environments. Runs write to `./outputs` by default. Set `THINKQE_OUT` to change this.

## 2. Runs

A single run:

```bash
MODEL=deepseek-ai/DeepSeek-R1-Distill-Qwen-14B SEED=0 bash scripts/run_thinkqe.sh biology
```

All runs in the paper:

```bash
# Main results: 5 models x 3 seeds x 9 datasets
conda activate thinkqe_main
bash scripts/reproduce_main.sh deepseek-ai/DeepSeek-R1-Distill-Qwen-14B
bash scripts/reproduce_main.sh open-thoughts/OpenThinker2-7B
PHI_ASIS=true bash scripts/reproduce_main.sh microsoft/Phi-4-reasoning   # with and without the parsing fix
conda activate thinkqe_qwen3
bash scripts/reproduce_main.sh Qwen/Qwen3-8B
bash scripts/reproduce_main.sh Qwen/Qwen3-14B

# Ablations and lambda sweep: R1-Distill-Qwen-14B on BRIGHT, 3 seeds
conda activate thinkqe_main
bash scripts/reproduce_ablations.sh

# Unbatched control run (original one-call-per-query generation)
MODEL=deepseek-ai/DeepSeek-R1-Distill-Qwen-14B BATCH=false bash scripts/run_thinkqe.sh dl19

# BM25 and BM25+RM3 (no GPU)
python scripts/bm25_rm3.py --out_dir outputs/baselines
```

The scripts run sequentially. On a cluster, submit each `scripts/run_thinkqe.sh` call as its own job. Each run folder contains the TREC run, `trec_eval` metrics and the raw generations of every round. Round 0 is BM25.

## 3. From runs to the paper

| Paper | Command |
|---|---|
| Table 1, dataset statistics | `python scripts/dataset_stats.py` |
| Table 2, reproduced effectiveness (mean ± SD over seeds) | `python scripts/collect_results.py` |
| Table 2, BM25+RM3 row | printed by `scripts/bm25_rm3.py` |
| Section 4.1, 45 ThinkQE-vs-BM25 tests | `python scripts/sig45.py` |
| Section 4.1, ten backbone pairs | `python scripts/significance.py --preset pairs` |
| Phi-4 with vs without the parsing fix | `python scripts/significance.py --preset phi` |
| Table 3, ablations and their Holm-adjusted tests | `python scripts/collect_results.py 14B` and `python scripts/significance.py --preset primary` |
| Section 4.3, λ sweep | `python scripts/collect_results.py 14B` (rows `lam1`–`lam6`) |

All tests are two-sided paired sign-flip tests with 20,000 permutations on per-query nDCG@10, averaged over seeds, with Holm correction within each family. `collect_results.py` also prints the published value next to each of our scores.

Expected nDCG@10 (×100, mean ± SD over three seeds):

| Model | DL19 | DL20 | BRIGHT (macro) |
|---|---|---|---|
| BM25 | 50.6 | 48.0 | 17.0 |
| BM25+RM3 | 52.2 | 49.0 | 15.0 |
| DeepSeek-R1-Distill-Qwen-14B | 66.9 ± 0.7 | 64.4 ± 0.8 | 34.7 ± 0.0 |
| Qwen3-8B | 64.7 ± 0.5 | 63.2 ± 0.9 | 34.9 ± 0.2 |
| Qwen3-14B | 67.2 ± 0.5 | 63.3 ± 0.7 | 35.2 ± 0.2 |
| OpenThinker2-7B | 64.6 ± 0.4 | 62.0 ± 1.3 | 33.9 ± 0.2 |
| Phi-4-reasoning | 65.8 ± 0.2 | 63.9 ± 0.1 | 35.6 ± 0.0 |

## Known differences

- **BRIGHT judgments.** BRIGHT's Hugging Face dataset was updated after ThinkQE was published. The legacy and newer judgments differ in biology, earth science, robotics and Stack Overflow. With the legacy version, BM25 scores 17.0 as in the original paper. With the newer one it scores 17.2. Set `BRIGHT_REVISION` before `download.sh` to get the version we used for the reproduction. Without it, `load_dataset` takes the latest version. As a check, BM25 (round 0 of any run) should score 18.2 nDCG@10 on biology.
- **Nondeterminism.** Generation samples at temperature 0.7. A fixed vLLM seed makes a run repeatable on the same hardware and software, but not across GPU types or vLLM versions. Expect differences of up to about two points between single runs, which is why we report three seeds.
- **Qwen3-14B on Stack Overflow.** The original paper reports 16.1. We get 28.6. This one cell accounts for the whole difference in the BRIGHT average.
- **Phi-4-reasoning** ends its reasoning with `</think>` and no newline. With the original parser, the whole reasoning trace becomes the expansion. `reproduce_main.sh` applies `--think_split "</think>"` to this model automatically.
- **TREC DL topics and qrels.** Pyserini 0.22.1 tries to download them from an Anserini URL that no longer exists. `download.sh` places them in Pyserini's cache first.
## Extensions and supplementary material

In addition to the reproduction experiments described above,
our submission investigates extended evaluation benchmarks,
retrieval dynamics, query difficulty and adaptive stopping.

| Component | Documentation |
|---|---|
| Extended experimental results | [Results overview](adaptive_stopping/ALL_RESULTS.MD) |
| Retrieval behaviour and query difficulty | [Analysis overview](retrieval_behavior_analysis/README.md) |
| TREC DL19 and DL20 retrieval dynamics | [Results](retrieval_behavior_analysis/retrieval_dynamics_comp/README.md) |
| BRIGHT retrieval dynamics | [Results](retrieval_behavior_analysis/retrieval_dynamics_bright/README.md) |
| Query difficulty and stopping oracles | [Results](retrieval_behavior_analysis/query_difficulty_analysis/README.md) |
| Query accumulation ablation | [Results](retrieval_behavior_analysis/retrieval_dynamics_comp/extensions/accumulation_ablation/README.md) |
| Adaptive stopping (AdaThinkQE) | [Implementation and documentation](adaptive_stopping/README.md), [Experimental results](adaptive_stopping/snellius/ADATHINKQE_BRIGHT_RESULTS.md) |

These documents provide the additional experimental configurations,
statistical analyses, figures, processed results and reproducibility
instructions supporting the extensions in the report.