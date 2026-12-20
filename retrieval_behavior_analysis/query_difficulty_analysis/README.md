# Query Difficulty and Adaptive Stopping Analysis

## 1. Overview

This README supports Section 6 (Query Difficulty and Expansion Dynamics) of the report. We examine whether initial BM25 effectiveness is associated with expansion gains and estimate the potential savings from query-specific stopping.

**Start here:** [Main results](#2-main-results) contain the report’s difficulty trajectories and stopping oracles. The [detailed results](#3-detailed-results), [statistical validation](#4-statistical-validation) and [supplementary analyses](#6-supplementary-analyses) provide additional evidence. See also [TREC retrieval dynamics](../retrieval_dynamics_comp/README.md) and [BRIGHT retrieval dynamics](../retrieval_dynamics_bright/README.md).

### Experimental configuration

| Setting | Value |
|---|---|
| Model | Qwen3.6 API |
| Seed | 0 |
| Expansion rounds | 3 |
| Feedback passages | 5 |
| Generated expansions per round | 2 |
| Temperature | 0.7 |
| Query repetition weight | 3 |
| Query accumulation | Enabled |
| Redundancy filtering | Enabled |
| Evaluation metric | nDCG@10 |

| Benchmark | Queries | Domains |
|---|---:|---:|
| TREC DL19 | 43 | 1 |
| TREC DL20 | 54 | 1 |
| BRIGHT | 749 | 7 |
| Total | 846 | 9 |

R0 denotes the original BM25 retrieval result before query expansion. R1–R3 denote the results after successive expansion rounds.

Unless otherwise specified, nDCG@10 is reported on a 0–100 scale. BRIGHT effectiveness is macro-averaged across its seven domains. Expansion-round savings are calculated across individual queries.

The local Qwen3.6-27B-FP8 trajectories used for the adaptive stopping extension are analysed separately in Section 6.

The final analysis replaces the earlier preliminary implementation (retained in Git history). API and local trajectories are reported separately because they are not interchangeable.

## 2. Main Results

### 2.1 Initial retrieval effectiveness and expansion gains

We separate queries with zero initial BM25 nDCG@10 and split positive scores into dataset-specific tertiles. Fixed thresholds of 25 and 50 (0–100 scale) provide a robustness check.

| Dataset | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| DL19 | 50.58 | 65.91 | 66.93 | 67.36 |
| DL20 | 47.96 | 66.81 | 66.51 | 67.66 |
| BRIGHT | 17.20 | 36.96 | 37.80 | 37.82 |

![Quantile-based difficulty trajectories](api_standard/figures/difficulty_trajectories_quantile.png)

*Mean nDCG@10 by initial effectiveness. Shading: pointwise 95% bootstrap intervals; dashed lines: groups with fewer than five queries, without intervals.*

On BRIGHT, zero- and low-effectiveness groups peak at R2; medium- and high-effectiveness groups peak at R1 under both definitions. Post-R1 gains differ significantly across difficulty groups (Holm-adjusted p = .00235, epsilon-squared ≈ .016–.017), but not on TREC. The BRIGHT zero-baseline group improves significantly from R1 to R2 under both definitions (adjusted p = .0012). The group effects are small and do not determine an optimal round for individual queries.

### 2.2 Per-query stopping oracle

For each query, the retrospective oracle selects the earliest round with maximal observed nDCG@10. R0–R3 allows skipping expansion; R1–R3 requires at least one expansion, matching AdaThinkQE’s decision space.

| Dataset | Fixed R3 | R0–R3 gain | Rounds saved | R1–R3 gain | Rounds saved |
|---|---:|---:|---:|---:|---:|
| DL19 | 67.36 | +1.39 | 47.3% | +1.01 | 42.6% |
| DL20 | 67.66 | +3.49 | 45.1% | +2.01 | 40.1% |
| BRIGHT | 37.82 | +3.21 | 68.5% | +2.13 | 53.9% |

Gains are nDCG@10 points relative to fixed R3; savings count expansion rounds, not measured runtime. Unrestricted savings partly reflect ties and persistent failures: on BRIGHT, 32.18% of queries remain at zero and 65.15% have multiple optimal rounds.

### 2.3 Difficulty-based lookup oracle

On BRIGHT, both difficulty definitions select R2 for zero- and low-effectiveness queries and R1 otherwise. The tertile-based lookup improves nDCG@10 by 0.52 points relative to R3 while saving 42.10% of expansion rounds. It is fitted and evaluated on the same queries. Additional lookup results for both definitions and all datasets are in [Section 3.7](#37-difficulty-based-lookup-oracle).

Original query length, examined as a label-free signal, has no significant within-domain association on BRIGHT after Holm correction. No tested query-length correlation on TREC survives correction either. See [query length results](#63-query-length-as-a-label-free-signal).

Together, these results indicate potential savings in expansion rounds, but the tested signals do not provide clear evidence that an adaptive stopping policy will improve effectiveness. The oracles require relevance judgments and estimate retrospective headroom, not deployable stopping performance.

## 3. Detailed Results

Supplementary tables for all difficulty groups, both classification methods and oracle variants.

### 3.1 Difficulty classification

<details>
<summary>Show results and details</summary>

Queries are classified using their initial R0 nDCG@10.

The group names Zero, Low, Medium and High refer to initial retrieval effectiveness rather than increasing difficulty.

Two classification methods are considered.

**Quantile-based classification**

- Zero: R0 nDCG@10 = 0.
- Low: positive scores up to the first tertile.
- Medium: scores above the first tertile and up to the second tertile.
- High: scores above the second tertile.

Tertiles are computed separately for each benchmark using only positive R0 scores. Queries with identical scores are not split across groups.

**Fixed-threshold classification**

- Zero: R0 = 0.
- Low: 0 < R0 <= 0.25.
- Medium: 0.25 < R0 <= 0.50.
- High: R0 > 0.50.

The fixed thresholds are defined on the internal 0–1 scale.

#### Quantile thresholds and group sizes

| Dataset | First tertile | Second tertile | Zero | Low | Medium | High |
|---|---:|---:|---:|---:|---:|---:|
| DL19 | 0.4380 | 0.5804 | 1 | 14 | 14 | 14 |
| DL20 | 0.3800 | 0.5776 | 2 | 17 | 18 | 17 |
| BRIGHT | 0.2566 | 0.5250 | 453 | 99 | 99 | 98 |

#### Fixed-threshold group sizes

| Dataset | Zero | Low | Medium | High |
|---|---:|---:|---:|---:|
| DL19 | 1 | 6 | 14 | 22 |
| DL20 | 2 | 8 | 19 | 25 |
| BRIGHT | 453 | 98 | 94 | 104 |

The Zero groups in DL19 and DL20 contain too few queries for reliable group-level inference.

</details>

### 3.2 Quantile-based effectiveness trajectories

<details>
<summary>Show results and details</summary>

#### DL19

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 1 | 0.00 | 29.13 | 23.32 | 28.48 |
| Low | 14 | 25.96 | 48.58 | 49.45 | 50.30 |
| Medium | 14 | 51.09 | 67.80 | 69.04 | 69.18 |
| High | 14 | 78.32 | 83.98 | 85.42 | 85.39 |

#### DL20

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 2 | 0.00 | 58.26 | 66.83 | 69.53 |
| Low | 17 | 23.14 | 49.99 | 49.25 | 52.16 |
| Medium | 18 | 47.40 | 68.78 | 68.04 | 68.21 |
| High | 17 | 79.02 | 82.54 | 82.11 | 82.35 |

#### BRIGHT

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 453 | 0.00 | 21.35 | 23.31 | 23.09 |
| Low | 99 | 16.00 | 42.56 | 44.29 | 44.10 |
| Medium | 99 | 37.59 | 60.31 | 59.27 | 59.47 |
| High | 98 | 79.73 | 83.19 | 80.83 | 81.99 |

BRIGHT group-level macro averages weight represented domains equally within each difficulty group.

Full results:

- [DL19](api_standard/dl19/results/difficulty_quantile_macro.csv)
- [DL20](api_standard/dl20/results/difficulty_quantile_macro.csv)
- [BRIGHT](api_standard/bright/results/difficulty_quantile_macro.csv)
- [BRIGHT per-domain results](api_standard/bright/results/difficulty_quantile_per_domain.csv)

</details>

### 3.3 Fixed-threshold effectiveness trajectories

<details>
<summary>Show results and details</summary>

#### DL19

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 1 | 0.00 | 29.13 | 23.32 | 28.48 |
| Low | 6 | 11.90 | 41.18 | 42.04 | 43.74 |
| Medium | 14 | 40.77 | 56.06 | 56.36 | 56.67 |
| High | 22 | 69.68 | 80.59 | 82.44 | 82.38 |

#### DL20

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 2 | 0.00 | 58.26 | 66.83 | 69.53 |
| Low | 8 | 14.42 | 39.86 | 44.90 | 48.78 |
| Medium | 19 | 36.86 | 66.20 | 62.62 | 63.40 |
| High | 25 | 70.97 | 76.58 | 76.36 | 76.79 |

#### BRIGHT

| Group | Queries | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|---:|
| Zero | 453 | 0.00 | 21.35 | 23.31 | 23.09 |
| Low | 98 | 15.96 | 42.49 | 44.23 | 44.09 |
| Medium | 94 | 36.59 | 58.61 | 57.58 | 57.51 |
| High | 104 | 77.68 | 83.59 | 80.96 | 82.49 |

The alternative classification preserves the main BRIGHT pattern: Zero and Low peak at R2, whereas Medium and High peak at R1.

Full results:

- [DL19](api_standard/dl19/results/difficulty_fixed_macro.csv)
- [DL20](api_standard/dl20/results/difficulty_fixed_macro.csv)
- [BRIGHT](api_standard/bright/results/difficulty_fixed_macro.csv)
- [BRIGHT per-domain results](api_standard/bright/results/difficulty_fixed_per_domain.csv)

</details>

### 3.4 Incremental and late expansion gains

<details>
<summary>Show results and details</summary>

For query q, the incremental gain at round r is:

    gain(q,r) = nDCG(q,r) - nDCG(q,r-1)

Total expansion gain is:

    total_gain(q) = nDCG(q,3) - nDCG(q,0)

Late expansion gain is:

    late_gain(q) = nDCG(q,3) - nDCG(q,1)

Late gain isolates the net benefit of continuing beyond the first expansion round.

#### BRIGHT quantile-based gains

| Group | R0 to R1 | R1 to R2 | R2 to R3 | Late gain |
|---|---:|---:|---:|---:|
| Zero | +21.353 | +1.960 | -0.226 | +1.734 |
| Low | +26.551 | +1.731 | -0.185 | +1.546 |
| Medium | +22.719 | -1.039 | +0.203 | -0.836 |
| High | +3.459 | -2.356 | +1.158 | -1.198 |

The Zero and Low groups exhibit positive mean late gains, whereas Medium and High exhibit negative mean late gains.

These are descriptive group-level results and do not imply that every query follows its group-average trajectory.

</details>

### 3.5 Per-query stopping oracle

<details>
<summary>Show results and details</summary>

Two oracle decision spaces are considered:

- Oracle R0–R3: allows stopping before any expansion.
- Oracle R1–R3: requires at least one expansion round.

For each query, the selected round maximises observed nDCG@10 within the allowed decision space. Ties are resolved by selecting the earliest optimal round.

Round savings are calculated as:

    savings = 100 * (1 - mean_selected_round / 3)

| Dataset | Policy | Macro nDCG@10 | Mean rounds | Savings (%) | Gain vs. R3 |
|---|---|---:|---:|---:|---:|
| DL19 | Fixed R3 | 67.361 | 3.000 | 0.00 | 0.000 |
| DL19 | Oracle R0–R3 | 68.749 | 1.581 | 47.29 | +1.387 |
| DL19 | Oracle R1–R3 | 68.375 | 1.721 | 42.64 | +1.014 |
| DL20 | Fixed R3 | 67.657 | 3.000 | 0.00 | 0.000 |
| DL20 | Oracle R0–R3 | 71.149 | 1.648 | 45.06 | +3.492 |
| DL20 | Oracle R1–R3 | 69.671 | 1.796 | 40.12 | +2.014 |
| BRIGHT | Fixed R3 | 37.821 | 3.000 | 0.00 | 0.000 |
| BRIGHT | Oracle R0–R3 | 41.035 | 0.944 | 68.54 | +3.214 |
| BRIGHT | Oracle R1–R3 | 39.946 | 1.383 | 53.89 | +2.125 |

Per-query results:

- [DL19 oracle](api_standard/dl19/results/per_query_oracle.csv)
- [DL20 oracle](api_standard/dl20/results/per_query_oracle.csv)
- [BRIGHT oracle](api_standard/bright/results/per_query_oracle.csv)

</details>

### 3.6 Optimal stopping-round distribution

<details>
<summary>Show results and details</summary>

#### Oracle R0–R3

| Dataset | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| DL19 | 4 | 18 | 13 | 8 |
| DL20 | 6 | 23 | 9 | 16 |
| BRIGHT | 317 | 240 | 109 | 83 |

#### Oracle R1–R3

| Dataset | R1 | R2 | R3 |
|---|---:|---:|---:|
| DL19 | 21 | 13 | 9 |
| DL20 | 28 | 9 | 17 |
| BRIGHT | 549 | 113 | 87 |

Under the restricted oracle, 73.30% of BRIGHT queries have their earliest optimal round at R1.

This percentage includes queries with tied effectiveness across multiple rounds.

The dataset-specific results directories also contain stopping-round distributions conditional on difficulty group, reported as counts and percentages.

</details>

### 3.7 Difficulty-based lookup oracle

<details>
<summary>Show results and details</summary>

Unlike the per-query oracle, the lookup oracle assigns one round to each difficulty group.

For BRIGHT, the group-level objective uses global domain-macro weights:

    weight(q) = 1 / (number_of_domains * queries_in_domain(q))

The selected round maximises weighted effectiveness for the queries belonging to that group. This ensures consistency with the overall domain-macro evaluation objective.

| Dataset | Classification | Zero | Low | Medium | High |
|---|---|---:|---:|---:|---:|
| DL19 | Quantile | 1 | 3 | 3 | 2 |
| DL19 | Fixed | 1 | 3 | 3 | 2 |
| DL20 | Quantile | 3 | 3 | 1 | 1 |
| DL20 | Fixed | 3 | 3 | 1 | 3 |
| BRIGHT | Quantile | 2 | 2 | 1 | 1 |
| BRIGHT | Fixed | 2 | 2 | 1 | 1 |

Allowing R0 does not change the selected mappings in these experiments.

The mappings are optimised and evaluated on the same queries. They therefore represent in-sample, relevance-dependent group-level benchmarks.

Full results:

- [Combined lookup oracle summary](api_standard/lookup_oracle_summary_all.csv)
- [DL19 mapping](api_standard/dl19/results/lookup_oracle_mapping.csv)
- [DL20 mapping](api_standard/dl20/results/lookup_oracle_mapping.csv)
- [BRIGHT mapping](api_standard/bright/results/lookup_oracle_mapping.csv)

</details>

## 4. Statistical Validation

### 4.1 Paired round comparisons

<details>
<summary>Show results and details</summary>

Adjacent expansion rounds are compared using paired, two-sided sign-flip permutation tests.

The analysis uses 20,000 random permutations, with exact enumeration for comparisons containing at most 16 nonzero paired differences.

Holm correction is applied jointly across the two difficulty definitions within each benchmark.

Groups containing fewer than five queries are excluded from inferential comparisons.

Main findings:

- DL19: significant first-round improvements in several positive-baseline groups.
- DL20: significant first-round improvements in selected Low and Medium groups.
- BRIGHT: significant first-round improvements in Zero, Low and Medium under both classifications.
- BRIGHT: the Zero group also improves significantly from R1 to R2 under both classifications (Holm-adjusted p = 0.00120).
- No other adjacent-round BRIGHT comparisons remain significant after correction.

[Complete paired test results](api_standard/difficulty_paired_tests_all.csv)

</details>

### 4.2 Differences between difficulty groups

<details>
<summary>Show results and details</summary>

Kruskal–Wallis tests evaluate whether total and late gains differ across difficulty groups.

Tests use pooled query-level observations, with Holm correction across the four comparisons within each benchmark.

| Dataset | Classification | Total gain adjusted p | Late gain adjusted p |
|---|---|---:|---:|
| DL19 | Quantile | 0.32347 | 1.00000 |
| DL19 | Fixed | 1.00000 | 1.00000 |
| DL20 | Quantile | 0.00188 | 0.44493 |
| DL20 | Fixed | 0.00057 | 0.07850 |
| BRIGHT | Quantile | <0.00001 | 0.00235 |
| BRIGHT | Fixed | <0.00001 | 0.00235 |

BRIGHT exhibits statistically detectable differences in late gains under both difficulty definitions.

However, the corresponding epsilon-squared effect sizes are small:

| Classification | Total gain | Late gain |
|---|---:|---:|
| Quantile | 0.05370 | 0.01734 |
| Fixed | 0.04422 | 0.01580 |

Initial effectiveness is therefore informative at the group level but does not explain most query-level variation.

Total gain is also mathematically coupled to initial effectiveness and available improvement headroom. The pooled Kruskal–Wallis tests do not independently control for domain differences.

[Complete group test results](api_standard/difficulty_group_tests_all.csv)

</details>

### 4.3 Bootstrap confidence intervals

<details>
<summary>Show results and details</summary>

Pointwise 95% percentile bootstrap confidence intervals are estimated using 10,000 resamples.

Complete query trajectories are resampled together to preserve the paired relationship between rounds.

For difficulty analyses, resampling is stratified by domain and difficulty group, with group assignments held fixed.

For overall oracle estimates, resampling is performed within domains.

#### BRIGHT quantile-based late gains

| Group | Mean | 95% CI |
|---|---:|---|
| Zero | +1.734 | [0.800, 2.687] |
| Low | +1.546 | [0.010, 3.188] |
| Medium | -0.836 | [-2.279, 0.566] |
| High | -1.198 | [-3.584, 1.470] |

#### Oracle gain over fixed R3

| Dataset | Oracle | Gain | 95% CI |
|---|---|---:|---|
| DL19 | R0–R3 | +1.387 | [0.726, 2.147] |
| DL19 | R1–R3 | +1.014 | [0.437, 1.715] |
| DL20 | R0–R3 | +3.492 | [1.900, 5.447] |
| DL20 | R1–R3 | +2.014 | [1.095, 3.108] |
| BRIGHT | R0–R3 | +3.214 | [2.597, 3.878] |
| BRIGHT | R1–R3 | +2.125 | [1.670, 2.650] |

Oracle gains are nonnegative by construction because R3 is included in both decision spaces. These intervals quantify query-sampling uncertainty in the observed theoretical headroom, not the performance of a learned stopping policy.

The intervals are pointwise rather than simultaneous and do not replace Holm-adjusted hypothesis tests.

Full results:

- [Difficulty confidence intervals](api_standard/difficulty_bootstrap_ci_all.csv)
- [Oracle confidence intervals](api_standard/oracle_bootstrap_ci_all.csv)

</details>

## 5. Figures

The main trajectory figure appears above. The other figures supplement the report.

### 5.1 Quantile-based difficulty trajectories

<details>
<summary>Show results and details</summary>

The report’s main figure is shown in [Section 2.1](#21-initial-retrieval-effectiveness-and-expansion-gains). [PDF version](api_standard/figures/difficulty_trajectories_quantile.pdf).

</details>

### 5.2 Fixed-threshold difficulty trajectories

<details>
<summary>Show results and details</summary>

![Fixed-threshold difficulty trajectories](api_standard/figures/difficulty_trajectories_fixed.png)

Alternative difficulty classification used to assess the robustness of the observed retrieval trajectories.

</details>

### 5.3 Quantile-based late expansion gains

<details>
<summary>Show results and details</summary>

![Quantile-based late gains](api_standard/figures/late_gains_quantile.png)

Mean change in nDCG@10 between R1 and R3. Error bars represent pointwise 95% bootstrap confidence intervals. Hollow markers indicate groups with fewer than five queries. Horizontal axis scales may differ across benchmarks.

</details>

### 5.4 Fixed-threshold late expansion gains

<details>
<summary>Show results and details</summary>

![Fixed-threshold late gains](api_standard/figures/late_gains_fixed.png)

Late expansion gains under the alternative difficulty definition.

</details>

### 5.5 Oracle effectiveness–efficiency trade-off

<details>
<summary>Show results and details</summary>

![Oracle trade-off](api_standard/figures/oracle_tradeoff.png)

Comparison of fixed-round policies, difficulty lookup oracles and per-query oracles. Effectiveness is measured relative to fixed R3. Savings count expansion rounds rather than measured runtime.

The lookup oracle markers nearly overlap for BRIGHT because both difficulty definitions produce almost identical trade-offs. Axis scales may differ across benchmarks.

</details>

### 5.6 Query length correlations

<details>
<summary>Show results and details</summary>

![Query length correlations](api_standard/figures/query_length_correlations.png)

Spearman correlations between original query length and retrieval outcomes on BRIGHT, comparing pooled correlations with average within-domain correlations.

Vector PDF versions of all figures are available in [api_standard/figures](api_standard/figures/).

</details>

## 6. Supplementary Analyses

### 6.1 Oracle diagnostics and persistent retrieval failures

<details>
<summary>Show results and details</summary>

Oracle savings must be interpreted in the context of tied effectiveness scores and persistent retrieval failures.

For BRIGHT API:

| Diagnostic | Queries | Percentage |
|---|---:|---:|
| Zero initial effectiveness | 453 | 60.48% |
| Zero effectiveness across all rounds | 241 | 32.18% |
| Identical effectiveness across all rounds | 276 | 36.85% |
| Multiple optimal stopping rounds | 488 | 65.15% |
| R0 strictly better than every expansion round | 38 | 5.07% |

These categories overlap.

Of the 453 initially unsuccessful queries, 212 achieve positive nDCG@10 in at least one subsequent round, corresponding to a recovery rate of 46.80%.

The earliest-optimal-round convention contributes to the large theoretical savings. In particular, stopping early on a persistently unsuccessful query saves expansion work without improving retrieval effectiveness.

Identical nDCG scores do not necessarily imply identical rankings.

</details>

### 6.2 BRIGHT domain-level diagnostics

<details>
<summary>Show results and details</summary>

| Domain | Queries | Initial zero | Persistent zero | Recovery rate (%) |
|---|---:|---:|---:|---:|
| Biology | 103 | 59 | 19 | 67.80 |
| Earth science | 116 | 45 | 11 | 75.56 |
| Economics | 103 | 62 | 44 | 29.03 |
| Psychology | 101 | 72 | 30 | 58.33 |
| Robotics | 101 | 72 | 52 | 27.78 |
| Stack Overflow | 117 | 76 | 45 | 40.79 |
| Sustainable living | 108 | 67 | 40 | 40.30 |

Recovery rates use the number of initially unsuccessful queries as their denominator.

The substantial differences in recovery rates illustrate domain heterogeneity. High theoretical round savings should not automatically be interpreted as successful retrieval.

Full results:

- [Combined oracle diagnostics](api_standard/oracle_diagnostics_all_datasets.csv)
- [BRIGHT domain diagnostics](api_standard/bright/results/oracle_domain_diagnostics.csv)

</details>

### 6.3 Query length as a label-free signal

<details>
<summary>Show results and details</summary>

Original query length is measured using whitespace-separated words from the R0 query topics.

Spearman correlations are computed between query length and:

- Initial retrieval effectiveness.
- First-round gain.
- Late expansion gain.
- Total expansion gain.
- Restricted oracle stopping round.

For BRIGHT, pooled correlations are compared with average within-domain Spearman correlations.

Within-domain significance is assessed using 10,000 permutations of outcomes within each domain. Holm correction accounts for multiple comparisons.

#### BRIGHT correlations

| Outcome | Pooled rho | Adjusted p | Within-domain rho | Adjusted p |
|---|---:|---:|---:|---:|
| Initial effectiveness | -0.1045 | 0.033572 | -0.0396 | 1.000 |
| First-round gain | -0.1409 | 0.001093 | -0.0309 | 1.000 |
| Late gain | +0.0059 | 1.000000 | -0.0050 | 1.000 |
| Total gain | -0.1361 | 0.001683 | -0.0389 | 1.000 |
| Oracle stopping round | +0.0100 | 1.000000 | +0.0274 | 1.000 |

Weak pooled associations are observed for initial effectiveness, first-round gain and total gain.

However, none of the average within-domain correlations remains statistically significant after correction.

No tested query-length correlation remains significant after correction on DL19 or DL20.

These findings provide no clear evidence of a consistent monotonic relationship between original query length and optimal stopping round. They do not rule out nonlinear or multivariate predictive relationships.

[Complete query length results](api_standard/query_length_correlations_all.csv)

</details>

### 6.4 Matched local BRIGHT oracle for AdaThinkQE

<details>
<summary>Show results and details</summary>

The adaptive stopping extension uses local Qwen/Qwen3.6-27B-FP8 trajectories, which differ from the API trajectories used in the main analysis.

A separate oracle is therefore computed using the exact local retrieval scores employed in the offline stopping experiments.

#### Local oracle results

| Policy | Macro nDCG@10 | Mean rounds | Savings (%) | Gain vs. R3 |
|---|---:|---:|---:|---:|
| Fixed R0 | 17.201 | 0.000 | 100.00 | -20.809 |
| Fixed R1 | 37.151 | 1.000 | 66.67 | -0.859 |
| Fixed R2 | 37.931 | 2.000 | 33.33 | -0.079 |
| Fixed R3 | 38.010 | 3.000 | 0.00 | 0.000 |
| Oracle R0–R3 | 41.068 | 0.929 | 69.03 | +3.058 |
| Oracle R1–R3 | 40.090 | 1.377 | 54.12 | +2.080 |

#### Local stopping-round distribution

| Oracle | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| R0–R3 | 315 | 248 | 110 | 76 |
| R1–R3 | 0 | 550 | 116 | 83 |

The local R1–R3 oracle provides an unrestricted effectiveness ceiling within the observed trajectories and the same stopping-round decision space as AdaThinkQE.

It is not a budget-matched oracle.

Full results:

- [Local oracle summary](local_standard/bright/results/oracle_summary.csv)
- [Local per-query oracle](local_standard/bright/results/per_query_oracle.csv)
- [Local stopping distribution](local_standard/bright/results/oracle_round_distribution.csv)

</details>

### 6.5 Local trajectory validation

<details>
<summary>Show results and details</summary>

The local data are retrieved from the extensions/adaptive_rounds branch of the ThinkQE repository.

Source directories:

- snellius/bright_ranking_convergence
- snellius/bright_lexical_gain
- snellius/bright_semantic_novelty

The source commit is recorded in [source_commit.txt](local_standard/bright/data/source_commit.txt).

Validation confirms:

- 749 unique queries across seven domains.
- 2,996 observations in each stopping-signal CSV.
- Complete R0–R3 trajectories for every query.
- Identical query identifiers and round indices across all three files.
- Maximum per-query nDCG difference of zero across the signal files.
- Recomputed domain means match the reported baseline within rounding precision.

The original local runs were launched with a lexical stopping threshold of 0.10. The source documentation confirms that all 749 queries completed three expansion rounds. The smallest eligible lexical gain was 0.207, explaining the absence of early stops.

These runs therefore provide complete trajectories for retrospective oracle evaluation.

The API and local oracle results are kept separate throughout the analysis.

</details>

## 7. Limitations

- The main analysis uses a single API seed. Bootstrap intervals quantify query-sampling uncertainty rather than generation-seed variability.
- API per-query effectiveness scores inherit the precision of the original evaluation exports.
- Initial nDCG-based difficulty requires relevance judgments and is not directly observable at deployment.
- Lookup oracle mappings are optimised and evaluated on the same queries.
- Per-query oracles use retrospective relevance information and are not implementable stopping rules.
- Earliest-optimal-round selection can increase theoretical savings for tied scores and persistent retrieval failures.
- Small difficulty groups limit statistical inference on DL19 and DL20.
- Total gain is mathematically coupled to baseline effectiveness and available improvement headroom.
- Pooled difficulty-group tests do not independently control for domain heterogeneity.
- Non-significant differences do not establish equivalence.
- Expansion-round savings do not necessarily translate into proportional runtime, token or monetary savings.
- Local and API trajectories differ and must not be mixed in stopping-policy comparisons.
- The analysis is restricted to the observed standard ThinkQE trajectories and does not establish whether the same stopping patterns hold without query accumulation or redundancy filtering.

## 8. Reproducibility

### 8.1 Directory structure

    query_difficulty_analysis/
        README.md
        scripts/
        api_standard/
            dl19/
                data/
                results/
            dl20/
                data/
                results/
            bright/
                data/
                results/
            figures/
            combined summary CSVs
        local_standard/
            bright/
                data/
                results/

### 8.2 Data provenance

API retrieval runs:

    /scratch-shared/scur0920/thinkqe/outputs/

DL19 and DL20 per-query evaluation source:

    /scratch-shared/scur0915/retrieval_analysis/official_ndcg/20261209_145424_242294/all_query_metrics.csv

BRIGHT per-query evaluation source:

    /scratch-shared/scur0915/retrieval_analysis_bright/bright_Qwen3.6_standard_k5_s0_r0-1-2-3/statistical_analysis/20261208_184829_475732/all_query_metrics.csv

Original query lengths are extracted from the corresponding API R0 topics files.

Local retrieval trajectories are obtained from the adaptive stopping extension's analysis CSVs.

The prepared per-query score files use nDCG@10 on a 0–1 scale. Summary tables and figures report effectiveness on a 0–100 scale.

### 8.3 Execution

Run the scripts from the query_difficulty_analysis directory using the thinkqe_310 Python environment.

The main API pipeline performs the following operations in order:

1. Prepare and validate per-query retrieval scores.
2. Assign quantile-based and fixed difficulty groups.
3. Compute paired and between-group statistical tests.
4. Compute per-query stopping oracles.
5. Compute oracle diagnostics.
6. Estimate bootstrap confidence intervals.
7. Compute difficulty-based lookup oracles.
8. Analyse original query length.
9. Generate figures.

### API analysis execution commands

    python scripts/01_prepare_data.py
    python scripts/02_query_difficulty.py
    python scripts/03_statistical_analysis.py
    python scripts/04_oracle_analysis.py
    python scripts/05_oracle_diagnostics.py
    python scripts/06_bootstrap_confidence_intervals.py
    python scripts/07_difficulty_lookup_oracle.py
    python scripts/08_query_length_analysis.py
    python scripts/09_generate_figures.py

Scripts 01 and 08 require access to the original source paths.
The remaining analyses can be reproduced from the prepared data
and intermediate results.

Python and package versions are recorded in [environment.txt](environment.txt).

For the matched local oracle:

    python scripts/10_prepare_local_data.py
    python scripts/04_oracle_analysis.py --base local_standard --datasets bright

The local preparation script expects the three stopping-signal CSVs and fixed_round_baseline.csv under local_standard/bright/data/.

### 8.4 Main output files

| File | Description |
|---|---|
| all_query_metrics.csv | Long-format per-query retrieval scores |
| per_query_scores.csv | One row per query with R0–R3 scores |
| per_query_difficulty.csv | Difficulty labels and expansion gains |
| difficulty_thresholds.csv | Classification thresholds |
| difficulty_quantile_macro.csv | Quantile-based macro trajectories |
| difficulty_fixed_macro.csv | Fixed-threshold macro trajectories |
| difficulty_paired_tests.csv | Paired round comparisons |
| difficulty_group_tests.csv | Between-group comparisons |
| difficulty_bootstrap_ci.csv | Difficulty-level confidence intervals |
| per_query_oracle.csv | Query-specific optimal rounds and scores |
| oracle_summary.csv | Oracle effectiveness and round savings |
| oracle_round_distribution.csv | Optimal stopping-round frequencies |
| oracle_diagnostics.csv | Ties and persistent failure diagnostics |
| oracle_domain_diagnostics.csv | Domain-level oracle diagnostics |
| oracle_bootstrap_ci.csv | Oracle confidence intervals |
| lookup_oracle_mapping.csv | Difficulty-to-round assignments |
| lookup_oracle_summary.csv | Lookup oracle performance |
| per_query_lookup_oracle.csv | Per-query lookup oracle decisions |
| query_length_correlations.csv | Query-length correlation results |
| per_query_length_analysis.csv | Original query lengths and outcomes |

### 8.5 Validation

The final numerical checks confirm:

- DL19 API: 43 complete query trajectories.
- DL20 API: 54 complete query trajectories.
- BRIGHT API: 749 complete query trajectories.
- BRIGHT local: 749 complete query trajectories.
- Unique domain/query identifiers within each experimental configuration.
- Finite effectiveness scores within the expected range.
- Correct oracle maximum scores and earliest optimal-round assignments.

No additional model inference is required to reproduce the difficulty and oracle analyses from the prepared retrieval scores.
