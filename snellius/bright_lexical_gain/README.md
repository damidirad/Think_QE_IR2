# Lexical information gain on BRIGHT

**ThinkQE (fixed 3 rounds) with Qwen3.6-27B-FP8.** This label identifies the seven local, seed-0 runs originally launched with lexical stopping at 0.10. All 749 queries completed three expansion rounds, and their final rankings are the round-3 rankings. The baseline averaged **38.01 nDCG@10** across the seven splits. The [baseline results and source paths](fixed_round_baseline.csv) retain the original run IDs for reproducibility.

## Distribution by round

Each plot shows four empirical cumulative distribution curves on the same 0–1 scale. At a cutoff on the x-axis, the curve height is the fraction of queries whose gain falls at or below that cutoff. The vertical dotted line marks the reported cutoff of 0.50. [Download all seven plots as a PDF](lexical_gain_distributions.pdf)

| BRIGHT split | Queries | Round 0 reference | Round 1 mean | Round 2 mean | Round 3 mean | Plot |
|---|---:|---:|---:|---:|---:|---|
| Biology | 103 | 1.000 | 0.927 | 0.457 | 0.293 | [PNG](biology.png) |
| Earth Science | 116 | 1.000 | 0.918 | 0.432 | 0.285 | [PNG](earth_science.png) |
| Economics | 103 | 1.000 | 0.913 | 0.430 | 0.305 | [PNG](economics.png) |
| Psychology | 101 | 1.000 | 0.911 | 0.442 | 0.310 | [PNG](psychology.png) |
| Robotics | 101 | 1.000 | 0.853 | 0.434 | 0.304 | [PNG](robotics.png) |
| Stack Overflow | 117 | 1.000 | 0.846 | 0.424 | 0.285 | [PNG](stackoverflow.png) |
| Sustainable Living | 108 | 1.000 | 0.922 | 0.443 | 0.298 | [PNG](sustainable_living.png) |
| **All queries pooled** | **749** | **1.000** | **0.898** | **0.437** | **0.297** | |

Round 0 contains the original query and seeds the vocabulary history. For the fourth curve, the original query is scored against empty history as a reference. Every query has at least one indexed term, so this gives 1.0 by construction. The stopping rule begins with round 1.

Gain fell on average in every split. Pooled median gain went from **0.913** in round 1 to **0.432** in round 2 and **0.292** in round 3. Round 3 had lower gain than round 2 for **710 of 749 queries (94.8%)**. The smallest eligible gain was **0.207** in round 2, which explains the zero early stops at 0.10. Round 3 is the cap and its gain describes what the final expansion adds.

Scores use the implementation's Lucene English analyzer and BM25 IDF from each split's index. Each score uses the unique analyzed terms from both current expansion samples, with the original query and all previous expansions as history. Recalculation matched all 1,498 logged round-1 and round-2 scores. Round-3 scores were computed from the saved expansions because the runner records the cap without scoring it. [Per-query gain and nDCG CSV](query_gains.csv) · [Round means, medians, and percentiles CSV](round_summary.csv)

## Threshold replay

The replay keeps each query's ranking from the first round with gain at or below the threshold, checking rounds 1 and 2 and otherwise keeping round 3. nDCG@10 is on a 0–100 scale and averages the seven splits equally. Work savings count expansion rounds across all queries against the fixed budget of 2,247. The sweep covers 0.00–1.00 in increments of 0.01 and includes each split. [Threshold sweep CSV](threshold_sweep.csv)

| Threshold | Stop after round 1 | Stop after round 2 | Finish round 3 | Expansion rounds saved | Mean nDCG@10 | Δ vs. fixed 3 rounds |
|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 0 | 0 | 749 | 0.00% | 38.01 | +0.00 |
| 0.35 | 0 | 88 | 661 | 3.92% | 37.98 | −0.03 |
| 0.38 | 0 | 165 | 584 | 7.34% | 37.96 | −0.05 |
| 0.40 | 0 | 247 | 502 | 10.99% | 37.86 | −0.15 |
| 0.45 | 0 | 450 | 299 | 20.03% | 37.86 | −0.15 |
| 0.50 | 0 | 596 | 153 | 26.52% | 37.88 | −0.13 |
| 0.55 | 0 | 697 | 52 | 31.02% | 37.87 | −0.14 |

**0.50 is a candidate for a follow-up run.** On this trajectory it kept two rounds for every query and skipped the third for 596 queries. Stack Overflow had the largest split-level loss at 0.50 (**−0.88 points**), even though the mean change was −0.13. **0.38** is a more conservative candidate if preserving mean nDCG is the priority. These are replay estimates from one seed on the same queries used to inspect thresholds. A separate seed or held-out split can test whether the trade-off holds.
