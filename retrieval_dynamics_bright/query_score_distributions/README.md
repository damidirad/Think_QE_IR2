# BRIGHT per-query retrieval effectiveness

## 1. Experimental setting

This analysis examines the distribution of individual nDCG@10 scores across retrieval rounds for the seven BRIGHT domains.

| Setting | Value |
|---|---|
| Model | Qwen3.6-27B-FP8 (local) |
| Seed | 0 |
| Queries | 749 |
| Retrieval rounds | R0-R3 |
| Observations | 2,996 |
| nDCG@10 scale | 0-100 |

The analysis uses saved fixed-round retrieval trajectories from the adaptive stopping experiments. All queries completed three expansion rounds.

These experiments are separate from the Qwen3.6 API experiments used in the main retrieval dynamics analysis.

## 2. Main findings

- The first expansion reduces the proportion of zero-score queries across all seven domains.
- Later rounds produce relatively small changes in the marginal score distributions.
- Retrieval effectiveness varies substantially across queries, with final-round population standard deviations ranging from 30.21 to 36.39 nDCG points.
- Robotics retains a median nDCG@10 of zero across all four rounds, despite improvements in mean effectiveness.
- Changes in mean effectiveness can hide changes elsewhere in the distribution. In Biology, both mean and median nDCG@10 increase from R1 to R2, while the proportion of zero-score queries also increases.

## 3. Distribution across retrieval rounds

![Per-query nDCG@10 distributions](figures/bright_ndcg_distributions.png)

Violin widths represent smoothed density estimates of individual query scores. Diamonds indicate means, circles indicate medians, and vertical bars indicate interquartile ranges. All panels use the same nDCG@10 scale.

[Download PDF](figures/bright_ndcg_distributions.pdf)

## 4. Detailed results

### Macro-average retrieval effectiveness

| Round | nDCG@10 |
|---|---:|
| R0 | 17.2008 |
| R1 | 37.1509 |
| R2 | 37.9306 |
| R3 | 38.0097 |

### Final-round distribution

| Domain | Mean | Median | Population SD | Zero-score queries |
|---|---:|---:|---:|---:|
| Biology | 56.17 | 69.34 | 36.10 | 21.36% |
| Earth Science | 58.92 | 61.71 | 34.24 | 11.21% |
| Economics | 28.90 | 11.28 | 34.39 | 48.54% |
| Psychology | 38.67 | 31.55 | 36.39 | 33.66% |
| Robotics | 21.64 | 0.00 | 30.21 | 55.45% |
| Stack Overflow | 32.19 | 26.41 | 33.29 | 40.17% |
| Sustainable Living | 29.57 | 17.72 | 32.24 | 37.96% |

### Percentage of queries with zero nDCG@10

| Domain | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| Biology | 57.28 | 19.42 | 21.36 | 21.36 |
| Earth Science | 38.79 | 11.21 | 12.07 | 11.21 |
| Economics | 60.19 | 47.57 | 47.57 | 48.54 |
| Psychology | 71.29 | 32.67 | 32.67 | 33.66 |
| Robotics | 71.29 | 59.41 | 55.45 | 55.45 |
| Stack Overflow | 64.96 | 42.74 | 39.32 | 40.17 |
| Sustainable Living | 62.04 | 38.89 | 37.96 | 37.96 |

Full descriptive statistics for every domain and round are available in [distribution_summary.csv](distribution_summary.csv). The zero_rate and perfect_rate columns are proportions on a 0-1 scale.

## 5. Methodology

Descriptive statistics are calculated separately for each domain and retrieval round using individual query scores.

The statistics include the mean, median, population standard deviation (ddof=0), first and third quartiles, and proportions of zero and perfect scores.

The macro-average nDCG@10 gives equal weight to each of the seven domain means.

Unlike bootstrap confidence intervals, which quantify uncertainty in estimated statistics, the violin plots describe variability across individual query observations.

## 6. Validation and reproducibility

Source branch: extensions/adaptive_rounds

Source commit: bd9a37904c187a013612f75ee146ca2eea284fde

Source files:

- snellius/bright_lexical_gain/query_gains.csv
- snellius/bright_ranking_convergence/query_jaccard.csv
- snellius/bright_semantic_novelty/query_novelty.csv
- snellius/bright_lexical_gain/fixed_round_baseline.csv

The source CSVs are preserved in the input directory, with line endings normalised to LF. All data values remain unchanged.

Validation confirmed:

- 2,996 unique query-round observations.
- Expected query counts for all seven domains.
- Four retrieval rounds per query.
- nDCG@10 scores within the 0-100 range.
- Agreement between per-query nDCG@10 scores in all three source CSVs within an absolute tolerance of 1e-8.
- Agreement with reported domain-level baseline means within 0.005 nDCG points, consistent with rounding.

To reproduce the figures and descriptive statistics, run:

    python plot_query_distributions.py

Dependencies: pandas, numpy and matplotlib.

## 7. Limitations

The analysis is descriptive and uses a single seed. Violin plots show marginal distributions and do not track individual query transitions between rounds.

Similar distributions across rounds do not imply that individual queries remain unchanged.

These results do not establish statistical equivalence between rounds or demonstrate that adaptive stopping preserves retrieval effectiveness.
