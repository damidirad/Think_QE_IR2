# BRIGHT per-query retrieval effectiveness

## 1. Experimental setting

We examine the distribution of individual nDCG@10 scores across retrieval rounds for the seven BRIGHT domains.

| Setting | Value |
|---|---|
| Model | Qwen3.6-27B-FP8 (local) |
| Seed | 0 |
| Queries | 749 |
| Retrieval rounds | R0–R3 |
| nDCG@10 scale | 0–100 |

Using the saved fixed-round results from the adaptive stopping experiments, we calculate the mean, median, population standard deviation, quartiles and proportion of zero-score queries for each domain and retrieval round.

## 2. Distribution across retrieval rounds

![Per-query nDCG@10 distributions](figures/bright_ndcg_distributions.png)

The violin plots show the distribution of individual nDCG@10 scores. Wider sections indicate a higher density of query scores. Diamonds represent means, circles represent medians, and vertical bars represent interquartile ranges.

[Download PDF](figures/bright_ndcg_distributions.pdf)

The largest changes in the distributions occur after the first expansion, with smaller changes in subsequent rounds. Biology and Earth Science achieve higher median scores, while Robotics retains a median of zero across all four rounds despite improvements in mean effectiveness.

## 3. Results

### Macro-average nDCG@10

| R0 | R1 | R2 | R3 |
|---:|---:|---:|---:|
| 17.20 | 37.15 | 37.93 | 38.01 |

### Final-round distribution

| Domain | Mean | Median | SD | Zero-score queries |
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

The first expansion reduces the proportion of zero-score queries across all seven domains. In Biology, both mean and median effectiveness increase from R1 to R2, while the proportion of zero-score queries also increases. This illustrates how aggregate improvements can hide differences in individual query outcomes.

Full descriptive statistics are available in [distribution_summary.csv](distribution_summary.csv).

## 4. Reproducibility

The analysis uses results from `extensions/adaptive_rounds` (commit `bd9a37904c187a013612f75ee146ca2eea284fde`).

The source CSVs are available in [input/](input/), with line endings normalised to LF and data values unchanged. Per-query scores were cross-checked across the source files and validated against the reported domain means.

To reproduce the figures and statistics:

    python plot_query_distributions.py

Dependencies: pandas, numpy and matplotlib.
