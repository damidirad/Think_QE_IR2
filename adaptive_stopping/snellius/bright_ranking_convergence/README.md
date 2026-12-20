# Top-10 ranking convergence on BRIGHT

The analysis uses the fixed-three-round ThinkQE runs with local Qwen3.6-27B-FP8, seed 0. For each query, round 1 compares the top 10 retrieved document IDs with the original BM25 top 10. Rounds 2 and 3 compare with the immediately preceding round. Round 0 compares the BM25 ranking with itself and gives a reference of 1.0. Only rounds 1 and 2 can trigger an early stop under the three-round cap. [Baseline scores and source paths](../bright_lexical_gain/fixed_round_baseline.csv)

## Distribution by round

Each curve gives the share of queries at or above a Jaccard cutoff. In the aggregate plot, gray lines show individual splits and the colored curves average those distributions with equal weight per split. All plots use the same axes. [Eight plots in one PDF](ranking_convergence_distributions.pdf) · [Aggregate PNG](all_splits.png)

| BRIGHT split | Queries | Round 0 reference | Round 1 mean | Round 2 mean | Round 3 mean | Plot |
|---|---:|---:|---:|---:|---:|---|
| Biology | 103 | 1.000 | 0.270 | 0.814 | 0.879 | [PNG](biology.png) |
| Earth Science | 116 | 1.000 | 0.274 | 0.837 | 0.908 | [PNG](earth_science.png) |
| Economics | 103 | 1.000 | 0.338 | 0.818 | 0.904 | [PNG](economics.png) |
| Psychology | 101 | 1.000 | 0.248 | 0.802 | 0.898 | [PNG](psychology.png) |
| Robotics | 101 | 1.000 | 0.316 | 0.759 | 0.848 | [PNG](robotics.png) |
| Stack Overflow | 117 | 1.000 | 0.302 | 0.758 | 0.854 | [PNG](stackoverflow.png) |
| Sustainable Living | 108 | 1.000 | 0.318 | 0.814 | 0.879 | [PNG](sustainable_living.png) |
| **Equal-weight split mean** | **749 total** | **1.000** | **0.295** | **0.801** | **0.881** | [PNG](all_splits.png) |

## Replay data

The replay tests the first qualifying expansion round at each threshold from 0.00 to 1.00. The aggregate nDCG@10 weights the seven split means equally. Expansion rounds saved are counted query by query against the fixed budget of 2,247 rounds. The saved top-10 sets were checked against the round-specific TREC runs for every query. [Full threshold sweep](threshold_sweep.csv) · [Per-query Jaccard and nDCG CSV](query_jaccard.csv) · [Round means and percentiles CSV](round_summary.csv) · [Threshold table in the BRIGHT report](../ADATHINKQE_BRIGHT_RESULTS.md#threshold-replay-comparison)
