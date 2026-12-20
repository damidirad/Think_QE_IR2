# ThinkQE results: Qwen3.6 (UvA LiteLLM API) on TREC DL, BRIGHT and CoverageBench (CRUX, CAsT 2020), plus BrowseComp-Plus

Status 2026-12-03: all runs finished, including the BrowseComp-Plus RAG evaluation. Every run, including BrowseComp-Plus, CRUX and CAsT, passed `snellius/check_trajectory.py` (`check_trajectory_report.txt` in each run folder).

- **ThinkQE retrieval runs:** 9 of 9 done (TREC DL19, DL20 and the 7 BRIGHT StackExchange domains).
- **CoverageBench CRUX (information coverage):** done for CRUX-MultiNews and CRUX-DUC04, including RAG report evaluation with closed-book and BM25 baselines; see section 2d.
- **CoverageBench CAsT 2020:** retrieval and RAG report evaluation done; see section 2e.
- **BrowseComp-Plus run:** done with DeepSeek-R1-0528-Qwen3-8B on a local GPU; see section 2b.
- **BrowseComp-Plus RAG evaluation:** done on that run's rankings, with Qwen3.6 answers, a gpt-oss-120b judge, and closed-book and BM25 baselines (2026-12-03); see section 2b.
- **RAG answer evaluation:** done for all 7 BRIGHT domains, with closed-book and BM25 baselines (2026-11-24). TREC DL has no reference answers, so it has no RAG evaluation.
- **Reproduction of the original paper (local models, 3 seeds):**
  - DL and BRIGHT results are merged with Qwen3.6 in section 1.
  - Ablations, query weight λ, pairwise model tests and compute are in section 1b.
  - All of these are taken from the paper draft.
- **Retrieval-dynamics analysis of the local-model runs (no API):** section 2c, taken from the paper draft.
- **Adaptive stopping (AdaThinkQE):** ranx Fisher randomization tests on nDCG@10 against ThinkQE's final round, computed from araudvee's matched replays with local Qwen3.6-27B-FP8 (2026-12-16); see section 2f.

All numbers are from one run with seed 0. The API seed is best-effort, so reruns are not bit-identical.

## 1. Retrieval results

Log files for every TREC DL and BRIGHT run are listed with full paths in section 4, under "Log files: TREC DL and BRIGHT ThinkQE runs".

### TREC DL: reproduction and Qwen3.6 (final round)
Passage retrieval, BM25 + ThinkQE, 3 expansion rounds.
- **Paper:** Table 3 of the original work.
- **Ours (reproduction):** mean ± std over 3 seeds with batched generation, from the paper draft's table `tab:dl`. In the draft source that table is currently commented out.
- **Δ:** ours − paper on nDCG@10, DL19 / DL20.
- **DL20:** evaluated on all 54 judged queries.
- **Last two rows:** the extension models. Qwen3.8-27B is 3 local seeds (mean only, scur0900). Qwen3.6 is via the API with 1 seed.

| Model | | DL19 MAP | DL19 nDCG@10 | DL19 R@1k | DL20 MAP | DL20 nDCG@10 | DL20 R@1k | Δ nDCG@10 |
|---|---|---|---|---|---|---|---|---|
| BM25 | Paper | 30.1 | 50.6 | 75.0 | 28.6 | 48.0 | 78.6 | |
| BM25 | Ours | 30.1 | 50.6 | 75.0 | 28.6 | 48.0 | 78.6 | 0.0 / 0.0 |
| BM25 + RM3 § | Ours | 34.2 | 52.2 | 81.4 | 30.1 | 49.0 | 82.4 | |
| R1-Distill-Qwen-14B | Paper | 45.9 | 68.8 | 89.3 | 43.9 | 64.7 | 87.8 | |
| R1-Distill-Qwen-14B | Ours | 45.3 ± 0.5 | 66.9 ± 0.7 | 88.4 ± 1.2 | 43.7 ± 0.9 | 64.4 ± 0.8 | 88.0 ± 0.4 | −1.9 / −0.3 |
| Qwen3-8B | Paper | 44.5 | 65.0 | 87.9 | 41.9 | 62.8 | 88.0 | |
| Qwen3-8B | Ours | 44.3 ± 0.3 | 64.7 ± 0.5 | 87.8 ± 0.6 | 41.9 ± 0.6 | 63.2 ± 0.9 | 88.4 ± 0.2 | −0.3 / +0.4 |
| Qwen3-14B | Paper | 45.2 | 64.9 | 88.4 | 42.4 | 63.5 | 88.4 | |
| Qwen3-14B | Ours | 46.1 ± 0.8 | 67.2 ± 0.5 | 88.5 ± 0.6 | 42.8 ± 0.2 | 63.3 ± 0.7 | 88.2 ± 0.2 | +2.3 / −0.2 |
| OpenThinker2-7B | Paper | 44.8 | 65.3 | 87.3 | 43.2 | 63.5 | 87.9 | |
| OpenThinker2-7B | Ours | 43.5 ± 0.2 | 64.6 ± 0.4 | 85.8 ± 0.3 | 42.0 ± 0.9 | 62.0 ± 1.3 | 87.6 ± 0.2 | −0.7 / −1.5 |
| Phi-4-reasoning † | Paper | 44.0 | 65.0 | 87.1 | 43.0 | 63.9 | 87.2 | |
| Phi-4-reasoning † | Ours | 44.5 ± 0.2 | 65.8 ± 0.2 | 88.2 ± 0.1 | 42.9 ± 0.1 | 63.9 ± 0.1 | 87.2 ± 0.3 | +0.8 / 0.0 |
| Qwen3.8-27B (not in paper) | Ours, 3 seeds | 45.7 | 66.6 | 88.3 | 46.3 | 66.9 | 87.9 | |
| **Qwen3.6 (API, not in paper)** | Ours, 1 seed | **46.0** | **67.4** | **89.0** | **46.1** | **67.7** | **88.7** | |

Footnotes:
- † **Phi-4-reasoning:** the answer is taken after `</think>` instead of `</think>\n`. In our software environment Phi-4-reasoning emits no newline after the tag (our `--think_split` option).
- § **RM3:** not in the original paper. Classical pseudo-relevance feedback with Anserini's default RM3 settings (10 feedback documents, 10 terms, original-query weight 0.5), deterministic.

Per round, Qwen3.6:

| Round | DL19 nDCG@10 | DL19 MAP | DL19 R@1k | DL20 nDCG@10 | DL20 MAP | DL20 R@1k |
|---|---|---|---|---|---|---|
| 0 (BM25) | 50.6 | 30.1 | 75.0 | 48.0 | 28.6 | 78.6 |
| 1 | 65.9 | 44.5 | 88.7 | 66.8 | 45.2 | 88.2 |
| 2 | 66.9 | 45.7 | 89.1 | 66.5 | 45.2 | 88.5 |
| 3 | 67.4 | 46.0 | 89.0 | 67.7 | 46.1 | 88.7 |

Recall at the top of the ranking, per round (relevance ≥ 2, from `*.metrics.json`):

| Round | DL19 R@5 | DL19 R@10 | DL20 R@5 | DL20 R@10 |
|---|---|---|---|---|
| 0 (BM25) | 11.4 | 17.5 | 15.8 | 24.7 |
| 1 | 15.5 | 23.6 | 23.7 | 35.6 |
| 2 | 15.5 | 24.6 | 24.3 | 34.5 |
| 3 | 16.2 | 25.0 | 25.2 | 35.0 |

DL queries have many relevant passages (often dozens), so R@5 and R@10 are low by construction. They measure the share of all relevant passages in the top 5 or top 10.

### BRIGHT (StackExchange): reproduction and Qwen3.6 (nDCG@10, final round)
- **Paper:** Table 4 of the original work.
- **Ours (reproduction):** mean ± std over 3 seeds, from the paper draft's table `tab:bright`.
- **Avg.:** mean of the seven domains. For ours it is the mean over seeds of the per-seed average.
- **Last row:** Qwen3.6, via the API with 1 seed.

| Model | | Bio. | Earth. | Econ. | Psy. | Rob. | Stack. | Sus. | **Avg.** |
|---|---|---|---|---|---|---|---|---|---|
| BM25 | Paper | 18.2 | 27.9 | 16.4 | 13.4 | 10.9 | 16.3 | 16.1 | 17.0 |
| BM25 | Ours | 18.2 | 27.9 | 16.4 | 13.4 | 10.9 | 16.3 | 16.1 | 17.0 |
| BM25 + RM3 § | Ours | 16.0 | 27.6 | 14.6 | 12.5 | 7.8 | 14.1 | 12.8 | 15.0 |
| R1-Distill-Qwen-14B | Paper | 47.3 | 52.5 | 29.2 | 40.0 | 19.3 | 28.0 | 27.9 | 34.9 |
| R1-Distill-Qwen-14B | Ours | 46.4 ± 0.8 | 51.7 ± 1.1 | 28.4 ± 0.5 | 38.7 ± 1.2 | 20.8 ± 1.1 | 28.5 ± 1.1 | 28.1 ± 0.0 | 34.7 ± 0.0 |
| Qwen3-8B | Paper | 49.8 | 55.3 | 27.6 | 36.7 | 19.9 | 29.0 | 28.3 | 35.2 |
| Qwen3-8B | Ours | 48.7 ± 0.8 | 54.2 ± 0.3 | 27.0 ± 0.9 | 36.3 ± 0.5 | 20.3 ± 0.6 | 28.8 ± 0.3 | 28.9 ± 0.2 | 34.9 ± 0.2 |
| Qwen3-14B | Paper | 51.5 | 53.2 | 27.8 | 37.2 | 22.0 | 16.1 ‡ | 27.5 | 33.6 |
| Qwen3-14B | Ours | 51.8 ± 0.4 | 54.0 ± 0.6 | 27.2 ± 0.7 | 37.4 ± 0.1 | 20.3 ± 0.8 | 28.6 ± 0.3 | 27.4 ± 0.3 | 35.2 ± 0.2 |
| OpenThinker2-7B | Paper | 50.5 | 54.1 | 25.8 | 36.7 | 18.1 | 28.2 | 28.9 | 34.6 |
| OpenThinker2-7B | Ours | 48.6 ± 0.5 | 52.7 ± 0.1 | 24.3 ± 0.9 | 36.3 ± 0.7 | 19.4 ± 1.0 | 29.1 ± 0.5 | 26.9 ± 1.1 | 33.9 ± 0.2 |
| Phi-4-reasoning † | Paper | 51.8 | 53.5 | 29.7 | 38.5 | 21.8 | 29.3 | 27.7 | 36.0 |
| Phi-4-reasoning † | Ours | 51.4 ± 0.8 | 53.6 ± 0.4 | 28.2 ± 0.6 | 38.7 ± 0.2 | 21.2 ± 0.7 | 28.3 ± 0.6 | 27.5 ± 0.3 | 35.6 ± 0.0 |
| **Qwen3.6 (API, not in paper)** | Ours, 1 seed | **56.7** | **58.1** | 29.2 | 38.4 | **23.6** | **30.4** | 28.4 | **37.8** |

Footnotes:
- ‡ **Paper's Qwen3-14B stackoverflow cell:** 16.1 is within 0.2 of BM25 (16.3) and 12.5 points below our 3-seed result, consistent with a run in which the expansions had no effect. With 28.6 in this cell, the paper's average for Qwen3-14B would be 35.4.
- † **Phi-4-reasoning:** answer extraction as in the DL table.
- § **RM3:** as in the DL table. RM3 lowers nDCG@10 on all seven domains.
- **Qwen3.6 round 0 does not exactly match the BM25 row.** Round 0 (plain BM25) of the Qwen3.6 runs gives 18.4 / 28.4 / 16.4 / 13.4 / 10.9 / 16.6 / 16.1, average 17.2; see the per-round table below. That is not exactly the BM25 row above: biology, earth science and stackoverflow are 0.2–0.5 higher. The cause has not been checked; one candidate is the raised Lucene clause limit (section 3) affecting a few very long queries. Compare Qwen3.6's gain over its own round 0 rather than over the BM25 row.

Per round, Qwen3.6, as nDCG@10 / R@100:

| Round | biology | earth_sci | economics | psychology | robotics | stackoverflow | sust_living | average |
|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 18.4 / 42.1 | 28.4 / 60.0 | 16.4 / 40.8 | 13.4 / 37.7 | 10.9 / 37.1 | 16.6 / 41.0 | 16.1 / 42.0 | 17.2 / 42.9 |
| 1 | 56.1 / 83.0 | 57.9 / 80.1 | 28.9 / 58.5 | 38.1 / 69.6 | 21.1 / 52.8 | 29.2 / 63.9 | 27.4 / 65.2 | 37.0 / 67.6 |
| 2 | 57.2 / 82.9 | 57.8 / 79.2 | 28.7 / 57.1 | 39.4 / 69.4 | 22.8 / 53.4 | 30.1 / 63.7 | 28.6 / 64.8 | 37.8 / 67.2 |
| 3 | 56.7 / 81.9 | 58.1 / 79.5 | 29.2 / 58.2 | 38.4 / 71.5 | 23.6 / 56.5 | 30.4 / 62.3 | 28.4 / 65.0 | 37.8 / 67.8 |

Per round, Qwen3.6, as R@5 / R@10. These come from trec_eval with the same qrels, computed afterwards from the saved `bm25-aug<r>_result_retrieval.trec` files, and are also appended to each run's `metrics_per_round.txt`:

| Round | biology | earth_sci | economics | psychology | robotics | stackoverflow | sust_living | average |
|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 16.4 / 22.4 | 24.7 / 32.9 | 10.8 / 17.7 | 11.1 / 15.8 | 10.3 / 14.5 | 14.3 / 19.8 | 12.7 / 20.7 | 14.3 / 20.6 |
| 1 | 47.6 / 59.2 | 49.1 / 59.7 | 23.4 / 31.5 | 37.1 / 46.6 | 20.5 / 24.1 | 23.2 / 33.9 | 26.7 / 34.8 | 32.5 / 41.4 |
| 2 | 49.1 / 59.8 | 48.8 / 59.1 | 22.2 / 33.2 | 36.2 / 46.5 | 22.3 / 25.4 | 24.1 / 33.8 | 27.8 / 35.4 | 32.9 / 41.9 |
| 3 | 48.8 / 60.0 | 48.5 / 59.3 | 23.7 / 32.3 | 35.6 / 45.7 | 21.1 / 27.5 | 24.3 / 34.0 | 27.3 / 35.5 | 32.8 / 42.0 |

R@5 is the share of a query's gold documents that are in the top 5 passed to the answer model in section 2. It more than doubles from BM25 (14.3) to ThinkQE's final round (32.8). This matches the short-answer refusals halving, from 41% to 21%.

Observations:
- **Gains by round:** almost all of the gain comes in round 1. Rounds 2 and 3 move nDCG@10 by about ±1.
- **Comparison with the local models:** Qwen3.6 averages 37.8 on BRIGHT (1 seed). The five reproduced local models average 33.9–35.6 (3 seeds), and the paper reports 33.6–36.0.
- **Biology and earth science:** the lead there is 4–10 points. Qwen3.6 is a recent model and may have seen BRIGHT or StackExchange data in training, so treat these two gaps with caution.
- **Truncated generations:** 4 of 4,494 BRIGHT generations hit the token limit and have no `</think>` (2 in earth_science, 1 in biology, 1 in psychology).
- **Mean completion length:** 2.8k–3.7k tokens per generation on BRIGHT and about 1.7k on DL.

## 1b. Reproduction study: ablations, query weight, model comparison and compute (local models, 3 seeds)

These tables come from the paper draft. They cover local vLLM runs of the original models. No API was used, and Qwen3.6 has no ablation runs.

### Ablations (R1-Distill-Qwen-14B, BRIGHT average nDCG@10)
- **Values:** every row is mean ± std over 3 seeds. "Calls" is the number of LLM generations per query.
- **p:** paired randomisation test (20k permutations) on all 749 BRIGHT queries, against each block's reference row.
  - Per-query scores are averaged over seeds.
  - Holm correction over the 7 pre-specified comparisons. Uncorrected: filter off p = 0.67, both off p = 0.88.

| Setting | Calls | Paper | Ours | p |
|---|---|---|---|---|
| ***Thinking (1 round, 2 samples)*** | | | | |
| With thinking (reference) | 2 | 32.5 | 31.9 ± 0.3 | |
| No thinking (NoThinking) | 2 | 29.8 | 29.4 ± 0.1 | <0.001 |
| ***Parallel scaling (1 round, k samples)*** | | | | |
| k = 1 | 1 | 30.5 | 30.1 ± 0.3 | <0.001 ᵃ |
| k = 2 | 2 | 32.5 | 31.9 ± 0.3 | |
| k = 3 | 3 | 32.3 | 32.6 ± 0.4 | |
| k = 4 | 4 | 32.7 | 32.8 ± 0.3 | <0.001 ᵇ |
| k = 5 | 5 | 32.6 | 32.6 ± 0.5 | |
| k = 6 | 6 | 33.1 | 32.9 ± 0.2 | <0.001 ᵇ |
| ***Corpus-interaction scaling (2 samples per round)*** | | | | |
| 1 round | 2 | 32.5 | 31.9 ± 0.3 | |
| 2 rounds | 4 | 34.4 | 34.4 ± 0.1 | |
| 3 rounds (full) | 6 | 34.9 | 34.7 ± 0.0 | |
| ***Loop components (3 rounds, 2 samples)*** | | | | |
| Full ThinkQE (reference) | 6 | 34.9 | 34.7 ± 0.0 | |
| − accumulation | 6 | 33.4 | 33.2 ± 0.2 | <0.001 |
| − redundancy filter | 6 | 34.2 | 34.5 ± 0.2 | 1.00 |
| − both (not in paper) | 6 | – | 34.6 ± 0.2 | 1.00 |

Footnotes: ᵃ vs. k = 2. ᵇ vs. corpus-interaction scaling with the same number of calls.

What the table shows:
- **Thinking and accumulation matter:** both effects are significant and reproduce the paper's direction.
- **Rounds beat samples at equal calls:** with the same number of calls, more rounds help more than more parallel samples (4 calls: 34.4 vs 32.8; 6 calls: 34.7 vs 32.9).
- **The redundancy filter has no measurable effect** in our runs.

### Query-repetition weight λ (R1-Distill-Qwen-14B, BRIGHT average nDCG@10)
- **λ:** the original query is repeated n = |expansions| / (|q| · λ) times, so a larger λ gives the expansions more weight.
- **Paper:** Table 13 of the original work (λ = 3: Table 4).
- **Ours:** mean ± std over 3 seeds.

| λ | Paper | Ours | Δ |
|---|---|---|---|
| 1 | 30.1 | 29.8 ± 0.5 | −0.3 |
| 2 | 33.3 | 33.3 ± 0.2 | 0.0 |
| 3 (default) | 34.9 | 34.7 ± 0.0 | −0.2 |
| 4 | 35.1 | 34.9 ± 0.6 | −0.2 |
| 5 | 35.1 | 35.7 ± 0.4 | +0.6 |
| 6 | 35.2 | 35.7 ± 0.1 | +0.5 |

### Pairwise comparison of the reasoning models (BRIGHT, all 749 queries pooled, nDCG@10, 3 seeds each)
- **Cells:** row model − column model, with the Holm-corrected p in parentheses (paired randomisation test, 10 comparisons).
- **Pooled nDCG@10:** given with each model name.
- **Result:** no difference is significant at α = 0.05.
- **Pooled vs. averaged:** pooling over all 749 queries weights domains by their size, so these values differ slightly from the 7-domain averages in the BRIGHT table.

| | R1 (34.8) | Q3-8B (35.1) | Q3-14B (35.4) | OT2 (34.1) |
|---|---|---|---|---|
| Q3-8B (35.1) | +0.3 (1.00) | | | |
| Q3-14B (35.4) | +0.6 (1.00) | +0.3 (1.00) | | |
| OT2 (34.1) | −0.7 (0.98) | −1.0 (0.19) | −1.3 (0.07) | |
| Phi-4 (35.7) | +0.9 (0.69) | +0.6 (1.00) | +0.3 (1.00) | +1.6 (0.07) |

Abbreviations: R1 = R1-Distill-Qwen-14B, Q3 = Qwen3, OT2 = OpenThinker2-7B, Phi-4 = Phi-4-reasoning. Qwen3.6 is not in this test, because its per-query scores come from one seed only.

### Compute (R1-Distill-Qwen-14B on one H100, BM25 + ThinkQE, 3 rounds)
- **Unbatched values:** for DL19 and per seed, these are estimated from the paper's latency (Table 14). Values marked * are from the paper's Table 14.
- **Batched values:** measured.
- **One seed:** covers all nine datasets (846 queries).
- **Last row:** an effectiveness check, comparing one unbatched run (original code path) with 3 batched seeds.

| | Unbatched | Batched | Speed-up |
|---|---|---|---|
| Generation / query | 45.4 s * | 2.3 s | ≈ 20× |
| DL19 job (wall clock) | ≈ 35 min | 8.5 min | ≈ 4× |
| One seed, 9 datasets | ≈ 12 GPU-h | 2.3 GPU-h | ≈ 5× |
| DL19 nDCG@10 | 66.1 | 66.9 ± 0.7 | – |

## 2. RAG answer evaluation (BRIGHT, top 5 documents of ThinkQE's final round)

EM, F1 and BERTScore are ×100. The judge score is on a 0–100 scale.

### Short answers (FlashRAG prompt)
| Domain | n | EM | F1 | BERTScore (rescaled) | BERTScore (raw) | Judge | Refusals |
|---|---|---|---|---|---|---|---|
| biology | 103 | 0.0 | 13.2 | -14.7 | 80.6 | 34.8 | 22 |
| earth_science | 116 | 0.0 | 13.9 | -13.2 | 80.9 | 38.3 | 22 |
| economics | 103 | 0.0 | 12.6 | -16.7 | 80.3 | 27.6 | 20 |
| psychology | 101 | 0.0 | 9.5 | -20.6 | 79.6 | 27.8 | 19 |
| robotics | 101 | 0.0 | 11.2 | -14.1 | 80.7 | 28.4 | 23 |
| stackoverflow | 117 | 0.0 | 13.3 | -12.5 | 81.0 | 47.5 | 14 |
| sustainable_living | 108 | 0.0 | 10.0 | -13.8 | 80.8 | 18.3 | 39 |
| **macro-average** | 749 | **0.0** | **12.0** | **-15.1** | **80.6** | **31.8** | 159 (21%) |

### Long answers (BRIGHT QA prompt)
| Domain | n | EM | F1 | BERTScore (rescaled) | BERTScore (raw) | Judge |
|---|---|---|---|---|---|---|
| biology | 103 | 0.0 | 23.4 | -14.9 | 80.6 | 75.6 |
| earth_science | 116 | 0.0 | 20.3 | -15.8 | 80.5 | 79.7 |
| economics | 103 | 0.0 | 19.5 | -18.3 | 80.0 | 62.1 |
| psychology | 101 | 0.0 | 18.8 | -18.8 | 79.9 | 62.3 |
| robotics | 101 | 0.0 | 13.0 | -22.5 | 79.3 | 56.8 |
| stackoverflow | 117 | 0.0 | 19.0 | -6.0 | 82.1 | 65.7 |
| sustainable_living | 108 | 0.0 | 21.3 | -15.8 | 80.5 | 57.8 |
| **macro-average** | 749 | **0.0** | **19.4** | **-16.0** | **80.4** | **65.7** |

Data quality:
- Across all 2 × 749 answers there are no empty answers and no unparsable judge outputs.
- One long answer (robotics) hit the token limit.
- Short answers average 30–46 words. Long answers average 520–800 words. The gold answers average 120–300 words.

How to read it:
- **EM is 0 by construction.** The gold answers are full StackExchange answers, so no answer can match one exactly.
- **BERTScore barely discriminates.** The raw score is about 80 for every style and domain. The rescaled score is negative because the generated answers and the gold answers are long and differ in length. Gold answers longer than 512 tokens are truncated for BERTScore.
- **The judge is the most informative metric.** Long answers score twice as high as short ones (65.7 vs 31.8), and the domains are clearly separated. F1 agrees, more weakly.
- **Refusals pull down the short-answer scores.** The FlashRAG prompt asks for an answer based on the given documents. In 21% of short answers the model replied that the documents do not contain the answer. This count comes from a regex, so it is approximate. Short-answer quality therefore mainly measures whether the top 5 documents contain the answer.

### Judge vs. refusals, and short vs. long answers
- **The judge score is the quality metric.** gpt-oss-120b sees the question, the answer and the reference, and rates how much of the reference content the answer covers (0–100). Every answer is judged.
- **The refusal count is a diagnostic, not a score.** It counts answers that decline, such as "The provided documents do not contain information…", found with a regex. Refusals are still judged and almost always get 0. In biology, 19 of 22 scored 0; partial refusals got 10–30. A low short-answer judge score therefore has two causes: retrieval failure (a refusal) or an incomplete answer. The refusal rate separates them.
- **Short and long answers use the same question and documents.** Only the instruction differs:
  - **short** (FlashRAG): "answer based on the given document, only the answer". Answers are 30–46 words, and the model refuses when the documents lack the answer, so this style mainly measures whether retrieval surfaced the answer. It is also penalised for brevity against references of 120–300 words.
  - **long** (BRIGHT): "think step by step… give a detailed answer". Answers are 520–800 words, refusals are ≤3%, and the model adds its own knowledge, so this style measures the full system (retrieval plus model).
- **Example:** biology query 0 (insects and LED light), with the same ThinkQE documents. The short answer was a refusal and got judge 0. The long answer, 604 words, got 80.
- The rubric asks for steps of 10, but the judge sometimes gives values in between (e.g. 95). They are kept as given.

### Baselines: closed book and BM25 (all 7 domains)
Each baseline uses the same answer model, sampling settings, judge, metrics and queries as the ThinkQE condition. Only the documents in the prompt change:
- **Closed book:** Qwen3.6 alone, with no documents (`--k 0`).
  - Short prompt: FlashRAG's no-retrieval prompt, "Answer the question based on your own knowledge. Only give me the answer and do not output any other words."
  - Long prompt: BRIGHT's QA prompt with the document blocks left out.
- **BM25:** the top 5 of round 0, i.e. plain BM25 on the original query with no expansion (`--round 0`).
- **ThinkQE:** the top 5 of round 3, as in the tables above.

Macro-averages over the 7 domains (749 queries):

| Condition | Short: F1 | Short: BERTScore raw | Short: Judge | Short: refusals | Long: F1 | Long: BERTScore raw | Long: Judge |
|---|---|---|---|---|---|---|---|
| Closed book | **12.8** | 78.9 | **36.6** | 3 | 18.4 | 80.1 | 64.3 |
| BM25 top 5 | 9.2 | 80.2 | 21.6 | 309 (41%) | 19.0 | 80.5 | 63.6 |
| ThinkQE top 5 | 12.0 | 80.6 | 31.8 | 159 (21%) | **19.4** | 80.4 | **65.7** |

EM is 0.0 in every condition.

Judge score per domain (short / long):

| Domain | Closed book | BM25 top 5 | ThinkQE top 5 |
|---|---|---|---|
| biology | 46.1 / 74.3 | 14.5 / 72.2 | 34.8 / 75.6 |
| earth_science | 40.2 / 74.2 | 24.5 / 74.8 | 38.3 / 79.7 |
| economics | 33.2 / 63.0 | 18.0 / 60.1 | 27.6 / 62.1 |
| psychology | 32.6 / 59.8 | 15.8 / 57.3 | 27.8 / 62.3 |
| robotics | 29.8 / 52.9 | 21.9 / 55.3 | 28.4 / 56.8 |
| stackoverflow | 48.1 / 67.2 | 45.8 / 67.4 | 47.5 / 65.7 |
| sustainable_living | 26.5 / 58.7 | 10.6 / 57.8 | 18.3 / 57.8 |
| **macro-average** | **36.6** / 64.3 | 21.6 / 63.6 | 31.8 / **65.7** |

Paired differences (same queries). Each row gives the macro-average difference with a 95% bootstrap CI (2,000 resamples of queries within each domain), the Wilcoxon signed-rank p over all 749 queries, and the number of domains where the first condition is ahead:

| Comparison | Short: Judge | Short: F1 | Long: Judge | Long: F1 |
|---|---|---|---|---|
| ThinkQE − BM25 | **+10.2** [+8.4, +12.1], p<1e-20, 7/7 | **+2.8** [+2.3, +3.3], p<1e-20, 6/7 | **+2.2** [+0.5, +3.9], p=0.04, 5/7 | **+0.4** [+0.2, +0.6], p=2e-4, 6/7 |
| ThinkQE − closed book | −4.9 [−7.1, −2.5], p=3e-6, 0/7 | −0.8 [−1.5, −0.1], p=0.10, 2/7 | +1.4 [−0.4, +3.3], p=0.77, 4/7 | **+1.0** [+0.8, +1.2], p<1e-18, 7/7 |
| Closed book − BM25 | +15.1 [+12.8, +17.3], p<1e-30, 7/7 | +3.6 [+2.9, +4.3], p<1e-20, 7/7 | +0.7 [−1.1, +2.5], p=0.11, 4/7 | −0.6 [−0.9, −0.4], p=4e-8, 0/7 |

What the baselines show:
- **ThinkQE's documents help more than BM25's in both styles.** Short answers gain +10.2 judge points and win in all 7 domains. Long answers gain +2.2, which is a small but significant difference.
- **Qwen3.6 alone is a strong baseline.** On long answers, closed book (64.3) sits between BM25 (63.6) and ThinkQE (65.7); neither difference to closed book is significant on the judge. The model already knows much of BRIGHT's StackExchange content (closed-book judge 74 on biology and earth science), which fits the contamination caveat in section 1. The retrieved documents improve word overlap with the reference (long-answer F1 +1.0 for ThinkQE over closed book, 7/7 domains) more than the judged content.
- **Short answers are best without documents.** The "answer based on the given document" prompt makes the model refuse when the top 5 lack the answer: 41% of the time with BM25, 21% with ThinkQE, and almost never in closed book, where it answers from its own knowledge. For this style, the gap between the RAG conditions reflects how often retrieval surfaces the answer. ThinkQE halves the refusals relative to BM25.
- **Closed-book side effect:** in 15 short answers and 2 long ones the model kept reasoning until it hit the 32k-token limit and gave no answer. Those answers score 0, which explains closed-book psychology's low BERTScore (raw 73.9).
- **Noise:** each condition has one answer sample per query at temperature 0.6. The CIs cover query variance, not answer-sampling variance, so treat differences of 1–2 judge points as tentative.

### Answer and reference lengths
Words, as median / mean / 90th percentile / max, over all 749 queries:

| | Short prompt | Long prompt |
|---|---|---|
| **Gold answer** (same for both) | 164 / 239 / 487 / 7,926 | same |
| Answer: closed book | 47 / 64 / 136 / 814 | 710 / 717 / 993 / 1,389 |
| Answer: BM25 top 5 | 16 / 29 / 71 / 230 | 685 / 688 / 951 / 1,374 |
| Answer: ThinkQE top 5 | 29 / 40 / 88 / 270 | 678 / 680 / 946 / 1,380 |
| Reasoning before the answer | ~1,200–1,300 median | ~1,200–1,350 median |

- **Gold answers:** only 10% have 50 words or fewer. The median ranges from 82 words (robotics) to 244 (biology).
- **Answer length:** short answers are 4–10× shorter than the gold; BM25's are the shortest because many are one-line refusals. Long answers are about 4× longer than the gold.

### Which prompt to report
- **Long prompt: the main RAG result.** It matches the reference format and BRIGHT's own QA protocol.
- **Short prompt: a secondary "grounded answering" diagnostic, not a quality metric.**
  - A ~30-word answer cannot cover a 164-word reference, so the coverage judge penalises length rather than correctness, EM is always 0, and F1 is dominated by the length mismatch.
  - It is still the most retrieval-sensitive setup (ThinkQE − BM25 = +10.2 judge, against +2.2 for long answers), because the model must answer from the documents and refuses when they lack the answer.
  - Report its refusal rate (BM25 41% → ThinkQE 21%) next to R@5 (14.3 → 32.8); both measure whether the answer reaches the top 5.
- **Bias in the long setup:** long answers are about 4× the reference length, and the coverage rubric never penalises extra text. This probably explains part of why closed book is so close to ThinkQE on long answers (64.3 vs 65.7).
- **Contrast with BrowseComp-Plus,** whose gold answers are short entities (median 2 words): there a single answer format with an "Exact Answer" line fits, and EM/F1 are meaningful.

## 2b. BrowseComp-Plus retrieval (DeepSeek-R1-0528-Qwen3-8B, local vLLM)

This ThinkQE run uses DeepSeek-R1-0528-Qwen3-8B on a local H100 with vLLM. BrowseComp-Plus data goes to the UvA proxy only with the supervisor's approval and the opt-in `THINKQE_ALLOW_API_BROWSECOMP=1`; that was used for the RAG evaluation below, not for this run.

- **Run:** Slurm job 29375184 on `gpu_h100`, 2 h 43 min, seed 0. It covers all 830 queries, with 1,660 generations per round and none missing the `</think>` split.
- **ThinkQE settings:** same as above, with `--max_demo_len 512`.
- **Long-document options:** `--index index_lean --text_index index --passage_text_depth 5 --fast_truncate true`. These leave the ranking unchanged; see `snellius/README_SNELLIUS.md`, "BrowseComp-Plus".
- **Evaluation:** trec_eval with `-c` over all 830 queries.
  - **evidence qrels:** the documents needed to answer the question.
  - **gold qrels:** the documents that contain the final answer.

| Round | Evidence: nDCG@10 | Evidence: R@5 | Evidence: R@10 | Evidence: R@100 | Evidence: R@1000 | Gold: nDCG@10 | Gold: R@5 | Gold: R@10 | Gold: R@100 | Gold: R@1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 1.63 | 1.18 | 1.73 | 4.66 | 13.65 | 1.66 | 1.39 | 2.06 | 6.10 | 17.28 |
| 1 | 1.80 | 1.31 | 1.68 | 4.56 | 13.09 | 1.96 | 2.10 | 2.58 | 6.68 | 17.74 |
| 2 | 1.91 | 1.38 | 1.78 | 4.62 | 12.28 | 2.23 | 2.14 | 2.82 | 6.78 | 16.05 |
| 3 | **2.05** | **1.50** | **1.93** | **4.99** | 12.17 | **2.48** | **2.53** | **3.13** | **6.99** | 16.05 |

What the table shows:
- **Top of the ranking:** BrowseComp-Plus queries are long, multi-constraint puzzles, and single-shot BM25 retrieval is close to the floor. ThinkQE's top-10 metrics improve steadily over the rounds: gold nDCG@10 goes from 1.66 to 2.48, and R@5 from 1.39 to 2.53.
- **Deep recall:** R@1000 falls as the accumulated expansions drift. Gold R@1000 drops from 17.7 after round 1 to 16.1, and evidence R@1000 from 13.7 to 12.2.
- **Smoke run:** the 20-query run `browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0` (jobs 29331147 and 29339037) was only a pipeline check. Its metrics are averaged over all 830 queries, so they are not meaningful.

### Do rounds 2–3 find new evidence? (BrowseComp-Plus, from the run logs)
This is the counterpart of the CRUX analysis in section 2d, with evidence documents in place of nuggets.
- **Script:** `python snellius/browsecomp_rounds.py`.
- **Output:** `outputs/browsecomp_rounds_examples.md`. It contains full tables and, per example query, the passages read, the expansions, the new evidence passages and the line in `trajectory.jsonl`.
- **The output file is private:** it holds BrowseComp-Plus queries, answers and passages, so it sits in the gitignored `outputs/` with mode 600 and must not be committed. This report gives only aggregate numbers and query ids.

| Round step | Evidence docs in top 10: gained / lost | Evidence R@10 (p) | Gold R@10 (p) | Evidence docs in top 100: gained / lost |
|---|---|---|---|---|
| 0 → 1 | +33 / −29 | −0.04 (0.85) | +0.52 (0.20) | +77 / −65 |
| 1 → 2 | +12 / −8 | +0.10 (0.33) | +0.24 (0.33) | +39 / −34 |
| 2 → 3 | +10 / −5 | +0.15 (0.22) | +0.31 (0.19) | +32 / −18 |

p: paired randomisation test over the 830 queries, uncorrected. No step is significant, unlike round 1 on CRUX.

- **The feedback loop rarely starts.**
  - ThinkQE learns from the top 5 passages, and on BrowseComp-Plus these almost never contain evidence. The LLM reads 0.05 evidence documents per query in round 1; only 40 of 830 queries read any, falling to 26 in round 2 and 19 in round 3.
  - Rounds 2–3 bring 14 evidence documents into the top 10 that no earlier round had, in 14 queries; 7 of them are gold. Only 3 come from a round in which the LLM read evidence.
- **Two queries show the full loop:**
  - **Query 383.** BM25 has one evidence document, at rank 59. Round 1 (no evidence read) moves evidence to ranks 4 and 6. Round 2 reads those two documents, and evidence ranks become 1, 3 and 5. The gold document never reaches the top 100.
  - **Query 978.** Round 1 reads one evidence document (BM25 rank 3). Evidence then fills ranks 1 and 2, and the gold document climbs from 21 to 10 to 9.
- **The answer comes from passages, not from the model's knowledge.**
  - An expansion contains the gold answer in only 9–12 queries per round. In most of these, the LLM had read a gold document that BM25 already had in the top 10: 9 of 11 in round 1.
  - In the 10 queries where the answer appears without a gold document read or ranked before, the gold document never enters the top 10.
- **Gradual climbs without feedback.** In queries 371, 587 and 715, the gold document rises round by round (587: 33 → 21 → 7; 715: absent → 3), although the LLM reads no evidence. Accumulated expansions shift the BM25 query.
- **Losses from accumulation.** In queries 15, 397 and 728, BM25 ranks the gold document first, and the LLM reads it in round 1. In 397 it even writes the answer. By round 3 the gold document has fallen to rank 21, 12 and 11: the accumulated expansions dilute the original query. 3 queries have a gold document in the top 10 for the first time in round 3, and 3 that had one after round 1 lose it. Overall, gold R@10 changes by +0.55 from round 1 to 3 (p = 0.08).
- **No cut-off traces:** all 4,980 generations finished with `stop` and have the `</think>` split. The CRUX failure mode does not occur here.
- **Conclusion.**
  - On BrowseComp-Plus, ThinkQE's rounds change very little. The mechanism works as on CRUX (read evidence → better query → more evidence), but it needs evidence in the top 5 to start, and BM25 provides that for under 5% of queries.
  - Most changes are slow drifts of documents up or down the ranking caused by accumulation, with gains and losses of similar size.
  - Single seed; with gains in 14 of 830 queries, none of the differences is significant.

### BrowseComp-Plus RAG answer evaluation (Qwen3.6 answers, gpt-oss-120b judge; all 830 queries)

Does ThinkQE's ranking help a reader answer the question? The same reader answers from three inputs: the top 5 documents of the run above (round 3), the BM25 top 5 (round 0, identical to the BrowseComp-Plus BM25 baseline), or no documents.

- **Proxy use:** with the supervisor's approval, BrowseComp-Plus prompts were sent to the UvA LiteLLM proxy (opt-in `THINKQE_ALLOW_API_BROWSECOMP=1`). They were not sent to any other service.
- **Expansion backbone:** the rankings come from the DeepSeek-R1-0528-Qwen3-8B run above, so the query expansions are not Qwen3.6's. A Qwen3.6-backbone ThinkQE run (job 29750627) was stopped in round 1: the proxy's Qwen3.6 backend (SURF willma) dropped connections and returned 502s for hours at a time (1.8–54 requests/h at concurrency 8, about 90/h when healthy). The reader is the same in all three conditions, so the comparison isolates the documents.
- **Protocol:** BrowseComp-Plus prompts and grader (`search_agent/prompts.py`); see section 3, "BrowseComp-Plus RAG answer evaluation".

| Condition | Accuracy | Correct | Calib. error | Mean conf. | EM | F1 | BERTScore (raw) | Cite prec. | Cite rec. | Evid. in top 5 | Gold in top 5 | Empty answers (32K cap / API error) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Closed book | 1.2 | 10 | 59.5 | 66.4 | 1.0 | 4.2 | 72.4 | – | – | – | – | 108 (73 / 35) |
| BM25 top 5 (round 0) | 2.7 | 22 | 56.5 | 64.6 | 1.4 | 5.2 | 74.2 | 14.7 | 0.8 | 4.8 | 2.9 | 86 (73 / 7) |
| ThinkQE top 5 (round 3) | 2.7 | 22 | 56.5 | 64.9 | 1.7 | 4.6 | 74.9 | 14.2 | 1.2 | 5.4 | 4.0 | 79 (64 / 12) |

All values ×100 except the counts. "Evid./Gold in top 5" is the share of queries whose 5 documents include at least one evidence or gold document. Calibration error is BrowseComp-Plus's RMS over confidence bins.

Paired comparison of the correct answers (exact McNemar test):

| | Only the first correct | Only the second correct | Both correct | p |
|---|---|---|---|---|
| ThinkQE vs BM25 | 12 | 12 | 10 | 1.00 |
| ThinkQE vs closed book | 18 | 6 | 4 | 0.023 |
| BM25 vs closed book | 18 | 6 | 4 | 0.023 |

Accuracy by whether the documents contain the answer:

| Condition | Gold doc in top 5: queries | Accuracy | No gold doc: queries | Accuracy |
|---|---|---|---|---|
| BM25 top 5 | 24 | 50.0 (12) | 806 | 1.2 |
| ThinkQE top 5 | 33 | 39.4 (13) | 797 | 1.1 |

What the tables show:
- **Documents help; ThinkQE's ranking does not change overall accuracy.** Both rankings double the closed-book accuracy (22 vs 10 correct, p = 0.023), but ThinkQE and BM25 tie at 22 correct, and only 10 of those queries are the same.
- **The answer has to be in the documents.** With a gold document in the top 5, the reader answers 39–50% correctly; without one, about 1%. ThinkQE puts a gold document in the top 5 for 33 queries instead of 24 (17 gained, 8 lost).
  - **Where the rankings differ, the gain reaches the answers.** In the 17 queries where only ThinkQE's top 5 contains a gold document, ThinkQE gets 6 correct against 0 for BM25. In the 8 where only BM25's top 5 contains one, BM25 gets 4 correct against 1 for ThinkQE.
  - **Why accuracy still ties.** That net gain of 3 is lost in the 789 queries with no gold document in either top 5, where correct answers come from luck or memory (10 vs 8). Overall accuracy is too coarse to show a retrieval gain that affects 25 of 830 queries; see `snellius/README_BROWSECOMP.md`.
- **Hard benchmark for this reader.** Qwen3.6 reasons for 11–12K tokens per answer on average, and 8–9% of answers hit the 32K cap and come back empty. For context, BrowseComp-Plus reports 3.5% for Qwen3-32B and 28.7% for gpt-oss-120b as search agents with BM25; those agents search several times, while this setup reads one fixed top 5, so the numbers are not directly comparable.
- **Overconfident.** Mean confidence is about 65% at 1–3% accuracy, so the calibration error is 56–60.
- **Citations:** about 14% of cited documents are evidence documents, and the citations cover about 1% of all evidence documents.
- **API errors:** 54 requests failed on the proxy for 6 hours each and count as wrong (`api_errors` in `metrics.json`). At these accuracies, re-sending them would change about one answer.

## 2c. Retrieval-dynamics analysis of the local-model runs (no API; from the paper draft)

These results come from the paper draft's "Extension and Further Analysis" section and appendix, not from this
document's Qwen3.6 runs. They analyse scur0900's local-GPU runs with 3 seeds. The analysis scripts are not in this repo.
The numbers were transcribed from the draft and cross-checked for internal consistency (group sizes, weighted means,
round-to-round gains, percentages and the per-query top-5 counts all add up). They were not recomputed from the run files.

### Query difficulty and expansion rounds (BRIGHT, 7 domains)
- 749 queries × 3 seeds = 2,247 query-seed observations, pooled over queries and seeds.
- The draft section does not name the model.
- Queries are grouped by their initial BM25 nDCG@10 x: Zero (x = 0), Low (0 < x ≤ 0.25), Medium (0.25 < x ≤ 0.50), High (x > 0.50).

Mean nDCG@10 per round:

| Difficulty | N | BM25 | R1 | R2 | R3 |
|---|---|---|---|---|---|
| Zero | 454 | 0.0000 | 0.1462 | 0.1824 | 0.1882 |
| Low | 99 | 0.1627 | 0.3532 | 0.3782 | 0.3811 |
| Medium | 94 | 0.3668 | 0.5852 | 0.5953 | 0.5915 |
| High | 102 | 0.7701 | 0.8227 | 0.8106 | 0.8044 |
| **Overall** | 749 | 0.1724 | 0.3208 | 0.3457 | 0.3482 |

These are pooled per-query means. The BRIGHT tables in section 1 are macro-averages over domains.

Mean marginal gain Δt = nDCG@10(t) − nDCG@10(t−1), and oracle gain = max over t ∈ {0..3} of nDCG@10(t), minus nDCG@10(3):

| Difficulty | R0→R1 | R1→R2 | R2→R3 | Oracle |
|---|---|---|---|---|
| Zero | +0.1462 | +0.0362 | +0.0057 | +0.0165 |
| Low | +0.1905 | +0.0250 | +0.0028 | +0.0440 |
| Medium | +0.2185 | +0.0101 | −0.0038 | +0.0622 |
| High | +0.0526 | −0.0121 | −0.0062 | +0.0762 |
| **Overall** | +0.1484 | +0.0249 | +0.0025 | +0.0340 |

Findings:
- **Zero-score queries:** 454 queries (60.6%) start at nDCG@10 = 0. Among those query-seed observations, nDCG@10 first becomes positive at R1 in 35.39%, at R2 in 4.26% and at R3 in 1.84%. The other 58.52% never recover.
- **Diminishing returns:** gains are +0.148 at R1, +0.025 at R2 and +0.003 at R3. Medium queries gain the most in R1. High-baseline queries lose in both R2 and R3.
- **Earlier rounds can be better:** stopping at the best round would add +0.034 on average and +0.076 for high-baseline queries. Choosing that round needs relevance judgments, so this is an upper bound, not a usable stopping rule. It motivates adaptive stopping based on signals available at retrieval time.

### Document-level dynamics (TREC DL19)
- Qwen3.8-27B, all 43 judged queries, 3 seeds, 3 rounds × 2 expansions.
- Including BM25, that is 516 top-5 lists with 2,580 document occurrences.

**Gold-document reachability:** gold means relevance ≥ 2. Recall is cumulative, counting the union of documents retrieved up to that round, so R1–R3 are higher than the per-round R@1k in section 1.

| Depth | R0 | R1 | R2 | R3 |
|---|---|---|---|---|
| 5 | 0.1137 | 0.1844 | 0.2017 | 0.2080 |
| 10 | 0.1751 | 0.2734 | 0.2870 | 0.2916 |
| 100 | 0.4910 | 0.6356 | 0.6499 | 0.6523 |
| 1000 | 0.7501 | 0.8881 | 0.8984 | 0.9023 |

At depth 1000, newly found gold documents per query-seed are 9.155 at R1, 0.419 at R2 and 0.093 at R3. 94.71% of all new discoveries happen in R1.

**Passage filter (redundancy):** reconstructed from the saved candidates with the original filter logic. Values are means per query-seed generation.

| | R1 | R2 | R3 |
|---|---|---|---|
| Inspected | 5.00 | 7.71 | 10.40 |
| Rejected | 0.00 | 2.71 | 5.40 |
| Accepted | 5.00 | 5.00 | 5.00 |
| Rejection rate (%) | 0.00 | 31.64 | 51.63 |
| Blacklist size | 0.00 | 2.71 | 5.47 |
| Generations affected (%) | 0.00 | 87.60 | 100.00 |

The rejection rate is a mean of per-generation ratios, so it is not Rejected / Inspected of the means. The filter always ends up with 5 distinct passages, but it has to read about twice as deep by R3.

**Semantic similarity:**
- Method: precomputed SBERT embeddings, calibrated on 20,349 unique judged documents from DL19 and DL20.
- Cross-round cosine similarity between distinct documents rises from 0.5530 at R1 to 0.6449 at R3. The draft says within-round similarity stays roughly stable but gives no numbers.
- Semantic novelty, measured over lists that introduce previously unseen documents, falls from 0.3297 to 0.2153.
- Conclusion: the retrieved documents converge, which motivates diversity-aware passage selection and adaptive stopping.

### Five DL19 case studies (Qwen3.8-27B, seed 0; appendix)
The draft chose these queries to show contrasting outcomes, so they are not a representative sample.

| Query | Text | BM25 | R1 | R2 | R3 | Δ (R3 − BM25) | Rel@5 (BM25→R1→R2→R3) | Pattern |
|---|---|---|---|---|---|---|---|---|
| 19335 | anthropological definition of environment | 0.605 | 0.747 | 0.817 | 0.838 | +0.233 | 2→4→5→5 | gradual improvement |
| 962179 | when was the salvation army founded | 0.066 | 1.000 | 1.000 | 0.940 | +0.874 | 0→5→5→5 | strong R1 gain |
| 489204 | right pelvic pain causes | 0.314 | 0.136 | 0.138 | 0.135 | −0.179 | 2→0→0→0 | decline |
| 182539 | example of monotonic function | 0.509 | 0.615 | 0.611 | 0.615 | +0.106 | 1→2→2→3 | moderate improvement |
| 183378 | exons definition biology | 0.377 | 1.000 | 0.943 | 0.943 | +0.566 | 2→5→5→5 | strong R1 gain |

nDCG@10 is shown per round. Rel@5 is the number of top-5 passages with grade ≥ 2.

Observations:
- **Top-5 overlap with the previous round:** 4–5 of 5 passages from R2 on in every case. The top of the ranking stops moving after R1.
- **Query 489204:** the expansions are fluent lists of causes, yet they replace both relevant BM25 passages with unjudged or grade-1 ones. A plausible expansion does not guarantee better retrieval.

## 2d. CoverageBench CRUX: information coverage (Qwen3.6)

CoverageBench (arXiv 2603.20034, `hltcoe/coveragebench`) links each topic's nuggets (sub-questions a good report
must answer) to the documents that support them. A ranking can then be scored on how many different nuggets its top
documents cover, not only on relevance. We use its CRUX part: report-style requests over one 565,015-passage news
corpus (`DylanJHJ/crux-mds-corpus`), with 100 MultiNews and 50 DUC04 topics.

- **Metrics** (`utils/coverage_metrics.py`):
  - **nDCG@10/20:** binary; a document is relevant if it supports at least one nugget.
  - **α-nDCG@20:** α = 0.5, rewards covering nuggets not yet covered higher in the ranking.
  - **StRec@20:** subtopic recall, the share of a topic's nuggets covered by the top 20.
  - **R@100:** recall of relevant documents.
  - The evaluator reproduces every number the paper reports for its released runs. Our round 0 (BM25, pyserini defaults) is identical to the paper's BM25 run.
- **ThinkQE settings:** as above, with `--max_demo_len 512`.
- **Jobs:** chained on genoa: 29620656 (MultiNews, 2 h 22 min) and 29620657 (DUC04, 1 h 16 min).
- **Baselines:** the paper's released runs, evaluated with the same code. "Rerank" rows rerank the first-stage top 100.

**CRUX-MultiNews (100 topics)**

| Run | nDCG@10 | nDCG@20 | α-nDCG@20 | StRec@20 | R@100 |
|---|---|---|---|---|---|
| ThinkQE round 0 (BM25) | 41.2 | 42.9 | 46.9 | 63.4 | 58.6 |
| ThinkQE round 1 | 52.8 | 55.6 | 57.8 | 72.9 | 74.8 |
| ThinkQE round 2 | 53.7 | 56.4 | 59.3 | 74.5 | 76.2 |
| **ThinkQE round 3** | **54.0** | **56.9** | **59.6** | **74.4** | **76.7** |
| BM25 → Rank1 rerank | 53.5 | 53.3 | 57.0 | 71.0 | 52.8 |
| BM25 → Qwen3 rerank | 48.9 | 49.3 | 55.1 | 68.9 | 52.8 |
| Qwen3-8B dense | 57.7 | 61.0 | 64.8 | 81.3 | 79.3 |
| Qwen3-8B dense → Rank1 rerank | 57.9 | 61.6 | 61.3 | 83.1 | 73.5 |
| Qwen3-8B dense → Qwen3 rerank | 58.1 | 62.0 | 65.2 | 81.7 | 73.5 |

**CRUX-DUC04 (50 topics)**

| Run | nDCG@10 | nDCG@20 | α-nDCG@20 | StRec@20 | R@100 |
|---|---|---|---|---|---|
| ThinkQE round 0 (BM25) | 53.0 | 44.8 | 47.6 | 65.9 | 48.0 |
| **ThinkQE round 1** | **68.3** | **61.6** | **61.2** | **76.4** | **67.5** |
| ThinkQE round 2 | 67.0 | 60.6 | 60.2 | 74.7 | 65.0 |
| ThinkQE round 3 | 67.6 | 60.8 | 60.1 | 74.4 | 64.9 |
| BM25 → Rank1 rerank | 72.2 | 61.0 | 61.6 | 73.2 | 41.1 |
| BM25 → Qwen3 rerank | 64.0 | 52.4 | 55.4 | 69.6 | 41.1 |
| Qwen3-8B dense | 77.9 | 70.1 | 65.2 | 81.4 | 74.6 |
| Qwen3-8B dense → Rank1 rerank | 81.2 | 75.4 | 67.6 | 83.8 | 65.1 |
| Qwen3-8B dense → Qwen3 rerank | 78.7 | 71.3 | 66.3 | 82.6 | 65.1 |

What the tables show:
- **Coverage gain over BM25:** the final round adds +12.7 (MultiNews) and +12.5 (DUC04) α-nDCG@20, and +11.0 and +8.5 StRec@20.
- **Against reranking BM25:** ThinkQE beats the Qwen3 reranker on both sets. Against Rank1, a reasoning reranker, it is ahead on MultiNews (α-nDCG@20 59.6 vs 57.0) and level on DUC04 (60.1 vs 61.6), with higher StRec@20 on both. Its R@100 is far higher, because expansion changes which documents are retrieved, while reranking only reorders BM25's top 100.
- **Against dense retrieval:** ThinkQE stays behind Qwen3-8B dense retrieval by 5.2 (MultiNews) and 5.1 (DUC04) α-nDCG@20.
- **Rounds:** almost all of the gain comes in round 1. On MultiNews rounds 2–3 add +1.8 α-nDCG@20 (p = 0.011). On DUC04 they lose 1.1 (p = 0.80), but this is not drift: one topic with a cut-off reasoning trace causes the whole loss (see "Do rounds 2–3 find new nuggets?" below).
- **Generation:** 900 generations in total: 9 hit the length limit, and 9 have no `</think>` split. The filter skipped 857 (MultiNews) and 435 (DUC04) documents, and the LLM never read below rank 12.
- **API usage:** 896 requests, 0.68M prompt and 3.22M completion tokens, 22 retries (all on MultiNews).
- **Caveats:** the topics are news events from 1990s–2010s that the LLM may know. Some reasoning traces call the retrieved passages "outdated" and draw on the model's own knowledge. The qrels are LLM-made, and the topic sets are small (50 topics for DUC04), so differences of 1–2 points are within noise.

Reproduce: `python snellius/coverage_eval.py rounds $WORK/outputs/crux_*_Qwen3.6__batched_s0` (setup: `snellius/README_SNELLIUS.md`, "CoverageBench CRUX").

### Do rounds 2–3 find new nuggets? (CRUX, from the run logs)
A nugget counts as covered when a passage in the top 20 supports it. Full tables, every topic with log pointers, expansions and passage text: `snellius/crux_rounds_examples.md`, generated by `python snellius/crux_rounds.py`.

| Round step | MultiNews: nuggets gained / lost | MultiNews: α-nDCG@20 (p) | DUC04: nuggets gained / lost | DUC04: α-nDCG@20 (p) |
|---|---|---|---|---|
| 0 → 1 | +93 / −17 | +10.8 (<0.001) | +93 / −18 | +13.6 (<0.001) |
| 1 → 2 | +16 / −3 | +1.5 (0.011) | +11 / −25 | −1.0 (0.87) |
| 2 → 3 | +5 / −5 | +0.3 (0.49) | +5 / −7 | −0.1 (0.83) |

p: paired randomisation test over topics, uncorrected.

- **Few new nuggets after round 1.**
  - Rounds 2–3 bring in 13 of 784 nuggets on MultiNews (8 topics) and 10 of 711 on DUC04 (4 topics) that were not in the top 20 of rounds 0–1. Only 3 of them first appear in round 3.
  - The LLM reads less new information each round. With the filter it reads deeper in the ranking (deepest rank 5 → 8 → 10), and the nuggets in passages it had not read before fall from 382 to 149 to 21 (MultiNews) and from 305 to 134 to 30 (DUC04).
- **How the 23 new nuggets arise:**
  - **The intended mechanism, once.** In multi_news-test-1942 (a UK hospital sued after a staff error), round 1 read no relevant passage and described the wrong case ("Royal Cornwall… retained surgical swab"). Its generic negligence wording still lifted two right passages into the top 5 (ranks 11 → 1 and >100 → 5). Round 2 read them, took the case's names from them ("Salford Royal… William Hannah"), and retrieved 5 new nuggets: coverage went from 5/10 to 10/10, and α-nDCG@20 from 36.8 to 73.0.
  - **Recovery from a bad round 1.** multi_news-test-4722 shows the same correction without new nuggets: round 1 invents "Snoqualmie… December 18, 2023", and round 2 corrects to "DuPont… December 18, 2017… 80 mph" and regains 4 nuggets BM25 already had.
  - **Another sample, not feedback.** 10 nuggets come from rounds in which the LLM read no relevant passage. For example, in duc04-test-7 a reworded description of the 1998 budget talks matched one passage at rank 15 with 6 nuggets.
  - **Rank cut-off effects.** 17 of the 23 come from passages at ranks 15–20, and 3 are lost again in round 3.
- **Why DUC04 round 1 beats round 3.** In duc04-test-12 (Gaza airport) one round-2 sample hit the 32K-token limit without `</think>`.
  - `extract_answer` ([thinkqe.py:68](../thinkqe.py#L68)) then returns the whole 15,725-word reasoning trace, which becomes part of the BM25 query.
  - α-nDCG@20 falls from 83.5 to 0. Accumulation keeps the trace in the query, so round 3 stays at 0.
  - 7 topics have such an expansion (4 MultiNews, 3 DUC04). Without them, α-nDCG@20 per round (0/1/2/3) is 46.6 / 59.9 / 60.6 / 60.5 on DUC04 and 47.9 / 59.2 / 61.0 / 61.3 on MultiNews.
  - The original code handles a truncated local generation the same way. Dropping samples with `finish_reason = length` would avoid it.
- **Harm without a cut-off.** In duc04-test-10 the round-3 expansion moves the 1998 fire to "2003… Göta Theatre" and loses a nugget found in round 2.
- **Conclusion.**
  - On CRUX, one round gives almost all of the coverage gain. Rounds 2–3 add new nuggets mainly when round 1 got the event wrong and the retrieved text corrects it, which happens rarely.
  - Otherwise, later rounds work like extra samples, and their gains are about as large as the losses from cut-off traces.
  - Single seed; the qrels are per source cluster, so passages about the same event from another cluster count as non-relevant.

### CRUX RAG report evaluation (all 150 topics)
Qwen3.6 writes a ~300-word report from the request and 20 passages. gpt-oss-120b then rates, per sub-question, whether the report answers it (CRUX's 0–5 answerability prompt).
- **Coverage:** the share of answerable sub-questions rated ≥ 3, following CRUX (arXiv 2506.20051).
- **Against CRUX's reference report:** ROUGE-1, BERTScore and BRIGHT's "% of reference content" judge (Ref. judge).

Setup: section 3.

| Condition | MultiNews: Coverage | MultiNews: ROUGE-1 | MultiNews: BERTScore raw | MultiNews: Ref. judge | DUC04: Coverage | DUC04: ROUGE-1 | DUC04: BERTScore raw | DUC04: Ref. judge |
|---|---|---|---|---|---|---|---|---|
| Closed book | 27.1 | 29.0 | 82.8 | 27.9 | 28.3 | 32.2 | 83.0 | 41.4 |
| BM25 top 20 (round 0) | 56.4 | 36.4 | 84.6 | 63.2 | 50.9 | **38.6** | 84.3 | 63.8 |
| ThinkQE top 20 (round 3) | **61.1** | **36.9** | 84.6 | **67.8** | **54.0** | 38.4 | 84.3 | **64.8** |
| Reference report (ceiling) | 95.6 | 100 | 100 | 100 | 94.6 | 100 | 100 | 99.6 |

Reports average 270–295 words. The reference reports average 226 words (MultiNews) and 418 (DUC04). There were no empty or cut-off reports, and all 7,000 sub-question ratings parsed.

Paired differences over the same topics (bootstrap 95% CI, Wilcoxon p, topics better/worse):

| Comparison | MultiNews: Coverage | MultiNews: Ref. judge | DUC04: Coverage | DUC04: Ref. judge |
|---|---|---|---|---|
| ThinkQE − BM25 | **+4.7** [+1.5, +7.8], p=0.009, 36/17 | **+4.7** [+1.0, +8.5], p=0.006 | +3.1 [−2.1, +7.9], p=0.15, 24/17 | +1.0 [−5.0, +6.4], p=0.41 |
| ThinkQE − closed book | +34.0, p<1e-14, 82/5 | +40.0, p<1e-14 | +25.7, p<1e-7, 47/1 | +23.4, p<1e-6 |
| BM25 − closed book | +29.3, p<1e-13, 78/5 | +35.4, p<1e-13 | +22.6, p<1e-6, 42/3 | +22.4, p<1e-6 |

What it shows:
- **Retrieval roughly doubles coverage here, unlike on BRIGHT.** The sub-questions ask for specific news details that Qwen3.6 cannot produce from memory, so closed book reaches only 27–28%.
- **ThinkQE beats BM25 significantly on MultiNews.** DUC04 shows the same direction, but its 50 topics are too few for significance.
- **ROUGE and BERTScore hardly separate ThinkQE from BM25.** They reward shared wording, not covered content.
- **The report-level gain is smaller than the retrieval-level gain.** On MultiNews ThinkQE adds about 11 StRec@20 points but 4.7 report-coverage points. The report covers about 82% of the retrievable sub-questions with ThinkQE's passages, against 89% with BM25's.
- **Judge check:** on the reference reports, our gpt-oss-120b judge gives 95.6 / 94.6 coverage against the CRUX authors' Llama-3.3-70B 94.5 / 93.1. The two judges agree on 93% / 92% of the individual sub-question decisions at τ = 3.

Jobs: 29875445 (MultiNews), 29875447 (DUC04); pilot 29872470 (5 topics per set, `crux_rag_*_lim5/`).

## 2e. CoverageBench CAsT 2020: retrieval coverage and RAG reports (Qwen3.6)

CAsT 2020 has 25 information needs, given as topic descriptions. Each has about 6 nuggets: the retained conversation turns, each a manually rewritten question with a canonical answer passage. The collection is MS MARCO passages + TREC CAR paragraphs (38.4M), searched with Pyserini's prebuilt `cast2019` BM25 index.

| Run | nDCG@10 | nDCG@20 | α-nDCG@20 | StRec@20 | R@100 |
|---|---|---|---|---|---|
| ThinkQE round 0 (BM25, Pyserini cast2019 index) | 46.1 | 42.6 | 34.8 | 60.3 | 15.5 |
| **ThinkQE round 1** | 66.5 | **64.4** | **47.1** | 67.1 | **21.4** |
| ThinkQE round 2 | 66.9 | 63.2 | 46.1 | **67.9** | 21.2 |
| ThinkQE round 3 (final) | **67.2** | 63.2 | 45.6 | 67.1 | 21.3 |
| Paper: BM25 (its own index) | 52.1 | 47.5 | 35.7 | 57.7 | 19.0 |
| Paper: BM25 → Rank1 rerank | 62.2 | 58.1 | 41.9 | 63.3 | 10.6 |
| Paper: Qwen3-8B dense | 74.5 | 70.0 | 43.7 | 59.7 | 28.7 |
| Paper: Qwen3-8B dense → Rank1 rerank | 72.6 | 70.0 | 42.7 | 61.9 | 16.2 |
| Paper: Qwen3-8B dense → Qwen3 rerank | 73.3 | 70.4 | 43.6 | 60.3 | 16.2 |

- **Over our BM25:** ThinkQE adds +20.6 nDCG@20, +10.8 α-nDCG@20 and +6.8 StRec@20, almost all in round 1. Rounds 2–3 slip slightly on α-nDCG@20.
- **Against the paper's runs, on coverage:** ThinkQE's final round is above all of them on α-nDCG@20 (45.6 vs at most 43.7) and StRec@20 (67.1 vs at most 63.3).
- **Against dense retrieval, on relevance:** dense retrieval stays ahead on nDCG@20 and R@100.
- **Caveat on the BM25 baseline:** our BM25 does not reproduce the paper's CAsT BM25 (nDCG@20 42.6 vs 47.5).
  - All of the paper's documents are in our index, but its scores are on a different scale (about 1.8×), and neither other k1/b values nor a repeated query reproduces its ranking.
  - The paper probably built its own index: its collection count is 38,429,852 vs 38,429,835 in Pyserini's.
  - ThinkQE vs our round 0 is a clean comparison on the same index. The paper's rows are reference only.
- **Evaluator check:** our evaluator reproduces the paper's CAsT numbers exactly for its BM25 and Qwen3-8B runs, and within 0.03 for the reranker runs (probably tie order in the released JSON).
- **Run statistics:** 150 generations, none cut off; the filter skipped 174 documents; 0.12M prompt + 0.40M completion tokens; 121 proxy retries. Job 29947754; `check_trajectory.py` passed.

**RAG reports (CAsT has no reference report, so coverage only).** The upper bound writes the report from the turns' canonical answer passages, as in CRUX's "oracle passages".

| Condition | Coverage | Mean rating (0–5) | Words |
|---|---|---|---|
| Closed book | 43.7 | 2.5 | 268 |
| BM25 top 20 | 43.9 | 2.2 | 280 |
| ThinkQE top 20 | 41.6 | 2.3 | 281 |
| Canonical passages (upper bound) | **61.1** | 3.0 | 277 |

Paired differences in coverage over the 25 topics:

| Comparison | Coverage difference | 95% CI | p | Topics better/worse |
|---|---|---|---|---|
| ThinkQE − BM25 | −2.2 | [−9.2, +4.8] | 0.29 | 7/9 |
| ThinkQE − closed book | −2.1 | [−9.8, +4.6] | 0.47 | 8/6 |
| Canonical passages − ThinkQE | **+19.5** | [+9.9, +29.6] | 0.003 | 16/2 |

What it shows:
- **On CAsT, better retrieval does not improve the reports.** Closed book, BM25 and ThinkQE are statistically tied.
- **Why:** the sub-questions are general knowledge (e.g. how to repair a garage door opener). Qwen3.6 answers 44% of them without documents, and the 20 retrieved passages add nothing on top.
- **The canonical passages do help:** one targeted passage per sub-question raises coverage by about 20 points, so the bottleneck is how precise the context is, not how much context there is.
- **Small topic set:** with 25 topics the CIs span about ±7 points.

RAG jobs: 29947778, plus 30023152, which reran the BM25 condition after a 45-minute proxy outage had stopped it. Setup: section 3; data: `snellius/prepare_cast.sh`.

## 2f. Adaptive stopping (AdaThinkQE): significance tests on BRIGHT (nDCG@10)

**The stopping rules.** AdaThinkQE (Alex Raudvee, branch `origin/extensions/adaptive_rounds`, `adathinkqe.py`) stops a query's expansion early once a stopping signal says more rounds would add little:
- **Ranking convergence:** top-10 Jaccard with the previous round ≥ t.
- **Lexical information gain:** BM25-IDF-weighted share of new terms ≤ t.
- **Semantic novelty:** embedding novelty of the newly retrieved top-10 passages ≤ t, using Reason-Embed vectors.

A rule stops at the first of rounds 1–2 that qualifies; otherwise the query runs all 3 rounds.

**The data: matched replays.** These are not the Qwen3.6 API runs from section 1. All results here are replays on one set of saved trajectories, made with the local model:
- seven fixed-3-round ThinkQE runs with **Qwen3.6-27B-FP8**, run locally with seed 0 (araudvee);
- for each rule and threshold, each query gets the ranking of the round where it would have stopped;
- so every row ranks the same queries from the same expansions, and the test is fully paired.

**The test.**
- ranx 0.3.21 Fisher randomization test against **Fixed R3**, which is ThinkQE's final round on the same trajectories;
- two-sided, paired per query, all 749 queries pooled, 100,000 permutations;
- Holm correction across the 7 comparisons in the main table.

The nDCG@10 column averages the 7 domains equally, as araudvee's report does. Averaging over all 749 queries instead gives about 0.2 higher for every row, with the same differences.

| System | nDCG@10 | Δ vs R3 | Avg rounds | Rounds saved | Queries better/tie/worse vs R3 | p | p (Holm) |
|---|---|---|---|---|---|---|---|
| BM25 (round 0) | 17.20 | −20.81 | 0 | 100% | 44/296/409 | <0.00001 | — |
| Fixed R1 | 37.15 | −0.86 | 1.00 | 66.7% | 136/442/171 | **0.024** | 0.17 |
| Fixed R2 | 37.93 | −0.08 | 2.00 | 33.3% | 92/545/112 | 0.64 | 1.00 |
| **Fixed R3 (ThinkQE final, control)** | **38.01** | — | 3.00 | 0% | — | — | — |
| Ranking ≥ 0.80 | 37.72 | −0.29 | 2.28 | 24.1% | 63/608/78 | 0.085 | 0.51 |
| Lexical ≤ 0.50 | 37.88 | −0.13 | 2.20 | 26.5% | 76/582/91 | 0.47 | 1.00 |
| Semantic ≤ 0.050 | 37.99 | −0.02 | 2.41 | 19.6% | 50/646/53 | 0.87 | 1.00 |
| Semantic ≤ 0.125 | 37.76 | −0.25 | 1.62 | 46.1% | 110/510/129 | 0.39 | 1.00 |
| Semantic ≤ 0.150 | 37.52 | −0.49 | 1.44 | 52.2% | 114/489/146 | 0.13 | 0.66 |

Other thresholds highlighted in araudvee's report. None is significant, even before correction:

| Rule | Thresholds: Δ vs R3 (rounds saved, p) |
|---|---|
| Ranking ≥ | 0.40: −0.42 (43.3%, 0.12) · 0.50: −0.42 (38.3%, 0.066) · 0.65: −0.18 (32.7%, 0.35) · 0.90: +0.02 (9.1%, 0.99) |
| Lexical ≤ | 0.35: −0.03 (3.9%, 0.51) · 0.38: −0.05 (7.3%, 0.50) · 0.40: −0.15 (11.0%, 0.12) · 0.45: −0.15 (20.0%, 0.37) · 0.55: −0.14 (31.0%, 0.44) |
| Semantic ≤ | 0.000: +0.05 (13.1%, 0.87) · 0.025: +0.03 (14.6%, 0.93) · 0.075: −0.16 (28.6%, 0.46) · 0.100: −0.21 (38.2%, 0.42) |

The live run is araudvee's real AdaThinkQE run with ranking convergence ≥ 0.80. It generated its own expansions, so it is not matched to the replays. It scores 38.55 nDCG@10 (+0.54 vs R3, 2.29 rounds, p = 0.15).

What it shows:
- **No significant loss.** No adaptive rule is significantly worse than running all 3 rounds, even before correction. The best trade-offs are Semantic ≤ 0.050 (−0.02 for 19.6% fewer rounds) and Lexical ≤ 0.50 (−0.13 for 26.5% fewer). Semantic ≤ 0.125 saves almost half the rounds for −0.25.
- **Stopping everyone after round 1 does hurt:** −0.86, p = 0.024, though it doesn't survive Holm (0.17). The adaptive rules recover most of that loss at similar or smaller savings, because they stop only the queries whose signal says they have converged.
- **Most queries don't change.** Between 489 and 646 of the 749 queries keep exactly the same top-10 score as R3.
- **Domain differences.** Testing per domain (uncorrected), the losses concentrate in stackoverflow and sustainable_living. Ranking ≥ 0.80 has p = 0.014 and 0.030 there. With 7 domains × 20 systems, some p < 0.05 are expected by chance. The full per-domain table is in `fisher_ndcg10.md`.

**Caveat: thresholds were chosen on the same queries.**
- The thresholds come from a sweep on these same 749 queries and one seed, so these p-values are optimistic for the adaptive rules.
- Each rule has a single threshold and the signals themselves use no relevance labels, so the bias is probably small. A held-out check is still needed before claiming "no loss":
  - choose a threshold to meet a fixed compute budget, without labels;
  - leave-one-domain-out selection;
  - or a new seed or dataset.

Nothing was regenerated; only the saved rankings were re-scored. As a check, the rebuilt runs reproduce araudvee's logged values exactly:
- per-query nDCG@10 of every round;
- stop counts and nDCG for all 18 thresholds;
- the live run's per-domain metrics.

Setup: section 3. Files: section 4.

## 3. Evaluation setup

### ThinkQE retrieval
- **Code:** `thinkqe.py` with `--generation_model litellm/Qwen3.6`, through `vllm_server/litellm_completion.py` (see `snellius/README_SNELLIUS.md`, "API models").
- **LLM:** Qwen3.6, served as `Qwen/Qwen3.6-27B-FP8` behind https://llmproxy.uva.nl. Thinking was on. The reasoning comes back separately and is rejoined as `<reasoning>\n</think>\n\n<answer>`.
- **ThinkQE hyperparameters (paper defaults):**
  - 3 rounds (`--num_interaction 3`), 2 samples per query per round (`--gen_num 2`)
  - temperature 0.7, top_p 1
  - 5 passages per prompt (`--keep_passage_num 5`), `--max_demo_len` 128 on DL and 512 on BRIGHT
  - accumulation on, redundancy filter on, query repeat weight 3
  - prompt plus output ≤ 32768 tokens
- **Seed:** 0. Each sample is a separate request with seed `seed*1000+i`.
- **Retrieval:** BM25 in pyserini 0.22.1, top 1000.
  - DL uses the `msmarco-v1-passage` index; BRIGHT uses the local indexes in `bright/data/pyserini_indexes/<domain>`.
  - The Lucene clause limit was raised to 16384. This changes nothing for queries under 1,024 unique terms. Without it, long round-3 queries were silently dropped.
- **Submission:**

  ```
  CHAIN=true BATCH=true EVAL_ARGS='--log_trajectory true --top_passages_format docids --top_passages_k 100' \
      bash snellius/submit_runs.sh litellm/Qwen3.6 <datasets>
  ```

  The jobs ran on genoa CPU nodes and were chained, so only one domain called the API at a time.
- **Metrics:**
  - DL: trec_eval (MAP and recall use relevance ≥ 2).
  - BRIGHT: nDCG@10 and R@100 against `bright/data/pyserini_qrels/<domain>.tsv`.

### RAG answer evaluation (`snellius/rag_eval.py`, `snellius/rag_eval.job`)
- **Input:** the original BRIGHT query and the top 5 documents of the final round (round 3), each capped at 1000 words.
  - In the short prompt, documents are shown as `Doc i: text` without titles, because BRIGHT doc ids leak the source question.
- **Reference answer:** BRIGHT `gold_answer`, the accepted StackExchange answer, taken from the HF `xlangai/BRIGHT` `examples` split. `$\begingroup$`/`$\endgroup$` markers are stripped.
- **Answer model:** Qwen3.6 with thinking on, temperature 0.6, top_p 0.95, n = 1, seed 0, max 32768 tokens. The answer is the text after `</think>`; the reasoning is stored as well.
- **Prompts:**
  - **short:** the FlashRAG default prompt (RUC-NLPIR/FlashRAG `base_prompt.py`): "Answer the question based on the given document. Only give me the answer and do not output any other words…"
  - **long:** BRIGHT's QA prompt (`generate_answer.py`): documents and the post in delimited blocks, ending with "Let's think step by step to address the query and give a detailed answer."
- **Judge:** gpt-oss-120b on the same proxy, temperature 0, using BRIGHT's judge prompt (`eval_claude.py`).
  - The judge scores 0–100 in steps of 10, as the percentage of the reference content the answer addresses.
  - The score is parsed from the last `SCORE:` in the output. A blank answer gets 0 without a judge call.
- **Baselines:** `--k 0` (closed book; FlashRAG's no-retrieval prompt for short answers, BRIGHT's prompt without documents for long ones) and `--round 0` (BM25 top 5); everything else is unchanged:

  ```
  sbatch snellius/rag_eval.job <the 7 BRIGHT run dirs> -- --k 0       # job 29617116 -> rag_eval_closedbook/
  sbatch snellius/rag_eval.job <the 7 BRIGHT run dirs> -- --round 0   # job 29617036 -> rag_eval_r0_k5/
  ```
- **Metrics:**
  - EM and token F1 use the FlashRAG/SQuAD normalisation (lowercase, strip punctuation and articles).
  - BERTScore F1 uses `bert-score` 0.3.13 with roberta-large, layer 17. Both raw and baseline-rescaled scores are reported.
  - All metrics are macro-averaged over domains.

### BrowseComp-Plus RAG answer evaluation (`snellius/rag_eval.py`, `snellius/rag_eval_bc.job`)
- **Input:** the BrowseComp-Plus question and the top 5 documents of a ranking, each cut to its first 512 Qwen3 tokens, shown as `[docid]` + text. Run folders named `browsecomp_*` switch `rag_eval.py` to this protocol.
- **Answer prompt:** BrowseComp-Plus's oracle prompt (`search_agent/prompts.py`, `QUERY_TEMPLATE_ORACLE`), adapted from "given documents" to "retrieved documents that may or may not contain the answer". It asks for `Explanation:` (citing docids in brackets), `Exact Answer:` and `Confidence:`. Closed book uses the simple-evals `QUERY_TEMPLATE` without documents.
- **Answer model:** Qwen3.6 with thinking on, temperature 0.6, top_p 0.95, n = 1, seed 0, max 32768 tokens.
- **Judge:** gpt-oss-120b, temperature 0, with BrowseComp-Plus's `GRADER_TEMPLATE` verbatim: it extracts the final answer and decides `correct: yes/no` against the short gold answer. Empty answers count as wrong without a judge call.
- **Metrics:** accuracy, and calibration error as in BrowseComp-Plus (`evaluate_run.py`: RMS over bins of 100, at least 100 confidences). EM, F1 and BERTScore are computed on the `Exact Answer` line (the whole answer if missing); BERTScore is reported raw, because baseline rescaling is meaningless for 1–3-word answers. Citation precision and recall are measured against the evidence documents, with BrowseComp-Plus's citation parser.
- **Jobs:** `rag_eval_bc.job` runs the three conditions as parallel processes in one 16-core rome job (16 SBU/h), because the work is API calls. `THINKQE_API_MAX_WAIT=21600` retries a request for up to 6 h; with `THINKQE_API_ON_FAIL=empty`, a request that still fails becomes an empty answer (`api_errors` in `metrics.json`) instead of stopping the condition.

### CoverageBench RAG report evaluation (`snellius/crux_rag_eval.py`, `snellius/crux_rag_eval.job`)
- **Protocol:** CRUX (Ju et al. 2025, arXiv 2506.20051; github.com/DylanJoo/crux). Data from `DylanJHJ/crux` (Apache-2.0), downloaded by `snellius/prepare_crux.sh`.
- **Report:** Qwen3.6 with thinking on, temperature 0.6, top_p 0.95, seed 0.
  - Prompt: CRUX's report-generation template, verbatim for closed book: "Instruction: {request}\nWrite a 300 words report as response.\n\nResponse: ".
  - With documents, the instruction adds "using the provided documents as references (some of which might be irrelevant)", followed by the passages as "Document [i]: text" (each capped at 400 words).
- **Conditions:**
  - closed book (`--k 0`)
  - BM25 top 20 (`--round 0`)
  - ThinkQE top 20 (final round)
  - `--oracle`: CRUX's reference report itself; on CAsT, a report written from the canonical answer passages
- **Judge:** gpt-oss-120b, temperature 0.
  - **Answerability:** CRUX's prompt, verbatim ("Determine whether the question can be answered based on the provided context? Rate … from 0 to 5 …"). One call per (report, sub-question); CRUX's parser takes the first integer.
  - **Coverage:** answerable sub-questions rated ≥ 3, divided by answerable sub-questions. A sub-question is answerable when it is supported by at least one gold passage in the nugget qrels; this is CRUX's `llm_prejudge` definition, with τ = 3.
  - **CRUX only:** BRIGHT's "% of the reference content" judge against the reference report, plus ROUGE-1/2/L (`rouge-score` 0.1.2, stemmed), token F1 and BERTScore.
- **Differences from CRUX:**
  - our judge is gpt-oss-120b, not Llama-3.x-70B, and runs greedy;
  - normalised density is not computed.
- **Runs:**

  ```
  sbatch snellius/crux_rag_eval.job $WORK/outputs/crux_multinews_Qwen3.6__batched_s0     # all four conditions
  sbatch snellius/crux_rag_eval.job $WORK/outputs/crux_duc04_Qwen3.6__batched_s0
  sbatch snellius/crux_rag_eval.job $WORK/outputs/cast2020_Qwen3.6__batched_s0
  python snellius/crux_rag_eval.py summary <run dirs>
  ```

### CAsT 2020 retrieval
- **Data:** `snellius/prepare_cast.sh` downloads the topics, nugget qrels, nuggets and the paper's runs (converted from JSON to TREC runs).
- **Index:** Pyserini's prebuilt `cast2019` index, unpacked to `$WORK/indexes/cast2019` (25 GB; MD5-checked).
- **Plain-text fix:** this index stores plain text, not JSON, so `thinkqe.py` (`passage_text`) and `check_trajectory.py` now use the stored text as is when it is not a JSON object. Indexes that store JSON are unaffected.
- **Settings:** `--max_demo_len 512`; otherwise as above.

### Adaptive-stopping significance tests (`snellius/adaptive_stat_tests.py`, `snellius/adaptive_stat_tests.job`)
- **Sources:** all in `/scratch-shared/araudvee/thinkqe/` (readable by scur0920 through an ACL).
  - Rankings: `outputs/<domain>_Qwen3.6-27B-FP8__ada-lexical-information-gain_lig010-r3_batched_s0/bm25-aug{0..3}_result_retrieval.trec`. These are the fixed-3-round trajectories; their 0.10 lexical threshold never fired.
  - Per-query stopping signals: `analysis/bright_{ranking_convergence,lexical_gain,semantic_novelty}/query_{jaccard,gains,novelty}.csv`.
  - Live run: `outputs/<domain>_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0/final_result_retrieval.trec`.
- **Qrels and nDCG@10:** `bright/data/pyserini_qrels/<domain>.tsv`, scored as the repo's BRIGHT evaluation does (trec_eval `ndcg_cut.10`, no excluded ids). Documents are ordered as trec_eval does (score descending, then docid descending), and ranx scores the top 10.
- **Test:** `ranx.statistical_tests.fisher_randomization_test`, the test behind `ranx.compare(stat_test="fisher")`.
  - Each system against Fixed R3: pooled over 749 queries, and per domain.
  - 100,000 permutations, seed 42.
  - ranx runs the permutations in parallel with numba, so the seed does not make runs bit-identical. p varies by about ±0.002 between runs.
  - Holm correction is applied within the main table and, separately, within the other thresholds.
- **Environment:** `ranx==0.3.21` in `thinkqe_qwen3` (`snellius/requirements_qwen3.txt`). Installing it added packages only.
- **Run:** `sbatch snellius/adaptive_stat_tests.job`. It takes about 2 minutes on the `cbuild` partition; the current budget does not include `genoa`. Job 30662200.

## 4. Where everything is (Snellius, readable by everyone)

Root: `/scratch-shared/scur0920/thinkqe/outputs/`

| Run | Folder | Slurm job(s) |
|---|---|---|
| DL19 | `dl19_Qwen3.6__batched_s0/` | 29399650 |
| DL20 | `dl20_Qwen3.6__batched_s0/` | 29399651 |
| biology | `biology_Qwen3.6__batched_s0/` | 29425749 |
| earth_science | `earth_science_Qwen3.6__batched_s0/` | 29425750 (crashed in round 3), 29461412 (final) |
| economics | `economics_Qwen3.6__batched_s0/` | 29425751 (crashed in round 3), 29461413 (final) |
| psychology | `psychology_Qwen3.6__batched_s0/` | 29425752 (crashed in round 3), 29461414 (final) |
| robotics | `robotics_Qwen3.6__batched_s0/` | 29425753 |
| stackoverflow | `stackoverflow_Qwen3.6__batched_s0/` | 29425754 |
| sustainable_living | `sustainable_living_Qwen3.6__batched_s0/` | 29425755 |
| BrowseComp-Plus (R1-0528-Qwen3-8B) | `browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/` | 29375184 |
| BrowseComp-Plus RAG evaluation | `browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/rag_eval_{final_k5,r0_k5,closedbook}/`; logs `_logs/rag_eval_bc_29943794_{final,r0}.log`, `_logs/rag_eval_29890460.out` (closed book) | 29943794 (ThinkQE and BM25), 29890460 (closed book); earlier attempts 29832704, 29750627–30 |
| BrowseComp-Plus smoke test (20 queries) | `browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0/` | 29331147, 29339037 |
| CRUX-MultiNews | `crux_multinews_Qwen3.6__batched_s0/` | 29620656 |
| CRUX-DUC04 | `crux_duc04_Qwen3.6__batched_s0/` | 29620657 |
| CAsT 2020 | `cast2020_Qwen3.6__batched_s0/` | 29947754 |
| CoverageBench RAG evaluation logs | `_logs/crux_rag_29875445.out` (CRUX-MultiNews), `_logs/crux_rag_29875447.out` (CRUX-DUC04), `_logs/crux_rag_29947778.out` and `_logs/crux_rag_30023152.out` (CAsT) | |
| BRIGHT RAG evaluation logs | `_logs/rag_eval_29425767.out` (ThinkQE, 4 domains), `_logs/rag_eval_29461415.out` (ThinkQE: earth_science, economics, psychology), `_logs/rag_eval_29617036.out` (BM25 baseline), `_logs/rag_eval_29617116.out` (closed-book baseline) | |
| Adaptive-stopping significance tests (section 2f) | `adaptive_stat_tests/`: `fisher_ndcg10.md` (all tables, per-domain p, validation, ranx report), `fisher_ndcg10.csv`, `per_query_ndcg10.csv` (per-query nDCG@10 and stop round for every system), `runs/*.trec` (top-100 ranking of each system), `config.json` | 30662200 |

`_logs/` also holds the logs of the first BRIGHT attempts, which failed on proxy errors (jobs 29421416–22 and 29424040), and of the DL19 smoke test (29396203).

### Log files: TREC DL and BRIGHT ThinkQE runs (Qwen3.6)
Full Slurm job logs, readable by every Snellius user. Each holds the arguments, per-round metrics, reasoning traces and the per-round API usage line.

Each run folder's `slurm_<job>.out` is a byte-identical copy of the original log in the repo root on scur0920's home, `/gpfs/home1/scur0920/Think_QE_IR2/thinkqe_tqe_<dataset>_Qwen3.6_b_s0_<job>.out`. That copy is only readable by scur0920.

| Run | Final log | Earlier attempts (failed or crashed) |
|---|---|---|
| DL19 | `/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0/slurm_29399650.out` | smoke test: `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_dl19_Qwen3.6_smoke5r1_s0_29396203.out` |
| DL20 | `/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0/slurm_29399651.out` | |
| biology | `/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/slurm_29425749.out` | `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_biology_Qwen3.6_b_s0_29421416.out`, `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_biology_Qwen3.6_b_s0_29424040.out` |
| earth_science | `/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/slurm_29461412.out` | `/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/slurm_29425750.out` (crashed in round 3), `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_earth_science_Qwen3.6_b_s0_29421417.out` |
| economics | `/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/slurm_29461413.out` | `/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/slurm_29425751.out` (crashed in round 3), `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_economics_Qwen3.6_b_s0_29421418.out` |
| psychology | `/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/slurm_29461414.out` | `/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/slurm_29425752.out` (crashed in round 3), `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_psychology_Qwen3.6_b_s0_29421419.out` |
| robotics | `/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/slurm_29425753.out` | `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_robotics_Qwen3.6_b_s0_29421420.out` |
| stackoverflow | `/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/slurm_29425754.out` | `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_stackoverflow_Qwen3.6_b_s0_29421421.out` |
| sustainable_living | `/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/slurm_29425755.out` | `/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_sustainable_living_Qwen3.6_b_s0_29421422.out` |

Each of these run folders also holds the consistency check and the per-round metrics: `check_trajectory_report.txt` and `metrics_per_round.txt`.

BRIGHT RAG evaluation logs:
- ThinkQE: `/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29425767.out` (4 domains) and `/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29461415.out` (earth_science, economics, psychology).
- BM25 baseline: `/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29617036.out`.
- Closed-book baseline: `/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29617116.out`.

The 3-seed reproduction runs of the local models (sections 1 and 1b) are scur0900's, in `/scratch-shared/scur0900/thinkqe/outputs/<dataset>_<model>__[<ablation>_]batched_s<seed>/`. Their final-round metrics are in `bm25-aug3_result_retrieval.trec.metrics.json` there.

The final jobs for earth_science, economics and psychology replayed every LLM response from the API cache, so their trajectories are identical to the generations of the crashed attempts.

Files in each run folder:
- `bm25-aug<r>_result_retrieval.trec`: TREC run file for round r (r = 0 is plain BM25, r = 3 is final).
- `*.metrics.json`: metrics per round.
- `*.responses.json`: the LLM outputs.
- `*.topics.jsonl`: the expanded queries.
- `*top-psgs.json`: the top-100 document ids.
- `trajectory.jsonl`: one line per query. Each round records the BM25 query, the doc ids the LLM read, the docs the filter skipped, the prompt, both responses, finish reasons, token counts, the expansions and the top-100 doc ids with scores.
- `run_config.json`: all arguments, git commit, package versions and the Slurm job id. `extra_args.txt` holds any extra arguments.
- `check_trajectory_report.txt` and `metrics_per_round.txt`: consistency check and per-round metrics.
- `slurm_<jobid>.out`: full job log, including reasoning traces and the per-round API usage line.
- `coverage_per_round.txt` (CRUX and CAsT): coverage metrics per round, with the paper's runs as reference rows.
- `crux_rag_<closedbook | r0_k20 | final_k20 | oracle>/` (CRUX and CAsT): the RAG report evaluation.
  - `prompts_report.jsonl`
  - `answers_report.jsonl` (report and reasoning)
  - `judge_report.jsonl` (per sub-question rating and judge text)
  - `per_query.tsv`
  - `metrics.json`
- `*.metrics_gold.json` (BrowseComp-Plus only): per-round metrics against the gold qrels. `*.metrics.json` there uses the evidence qrels.
- `rag_eval_final_k5/` (BRIGHT and the BrowseComp-Plus run; BrowseComp-Plus uses `*_browsecomp.jsonl` files):
  - `prompts_{short,long}.jsonl`
  - `answers_{short,long}.jsonl` (answer, reasoning, finish reason, tokens)
  - `judge_{short,long}.jsonl` (judge text and parsed score)
  - `per_query.tsv` (all metrics per query and style)
  - `metrics.json`
- `rag_eval_r0_k5/` and `rag_eval_closedbook/` (BRIGHT and the BrowseComp-Plus run): the same files for the BM25 and closed-book baselines.

Other locations:
- **API response cache:** `/scratch-shared/scur0920/thinkqe/api_cache/`, readable by the owner only. Reruns with the same settings replay from it at no cost.
- **Original Slurm logs:** in the repo root on scur0920's home, named `thinkqe_tqe_<ds>_Qwen3.6_b_s0_<job>.out` and `rag_eval_<job>.out`. Home is not purged.

Reproduce the tables:

```
source snellius/common.sh
python snellius/rag_eval.py summary $WORK/outputs/*_Qwen3.6__batched_s0     # add --sub rag_eval_r0_k5 or --sub rag_eval_closedbook for the baselines
cat $WORK/outputs/<run>/metrics_per_round.txt
```

**BrowseComp-Plus folders** contain the decrypted benchmark questions in plain text, in `*.topics.jsonl`, `trajectory.jsonl`, `*.responses.json` and the Slurm logs. They are readable by Snellius users, but the dataset's terms require they stay off the web. Do not copy them off Snellius, commit them to git, paste them into chatbots or send them to an API. The one exception is the supervisor-approved UvA LiteLLM proxy used for the RAG evaluation in section 2b. The `rag_eval_*` folders there also hold the questions and gold answers (`prompts_browsecomp.jsonl`). Aggregate metrics, such as the table in section 2b, are fine to share.

### Retention
`/scratch-shared` deletes files that have not been used for about 14 days.

- Everything under `/scratch-shared/scur0920/` was touched on 2026-12-02, so it is safe until about **2026-12-16**.
- To refresh, run `find /scratch-shared/scur0920 -exec touch -h {} +`. Only the owner can do this.
- Copy anything you want to keep long-term elsewhere.
- Many of scur0900's runs are already purged: the R1-14B DL runs and the ablations. The R1-14B BRIGHT, Qwen3-8B and Qwen3.8-27B DL results in the tables above still exist as of 2026-11-23.
