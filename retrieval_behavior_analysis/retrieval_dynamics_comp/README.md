# ThinkQE retrieval dynamics: TREC DL19 and DL20

This README supports Section 6 (Retrieval Dynamics) of the report. It covers the final Qwen3.6 API runs on DL19 and DL20 (seed 0), using official nDCG scores.

**Start here:** [Main findings](#2-main-findings) and [accumulation ablation](#accumulation-ablation) correspond to the report. The [detailed results](#4-detailed-results), [metric definitions](#5-mathematical-definitions-and-statistical-methodology) and [supplementary figures](#6-supplementary-figures) provide supporting evidence. See also [BRIGHT](../retrieval_dynamics_bright/README.md) and [query difficulty](../query_difficulty_analysis/README.md).

Earlier Qwen3.8 experiments and superseded exponential-gain nDCG results are excluded.

| Setting | Value |
|---|---|
| Queries | DL19: 43; DL20: 54 |
| Model | Qwen3.6 API |
| Rounds | R0 + three expansions |
| Feedback / expansions | 5 / 2 |
| Temperature / repeat weight | 0.7 / 3 |
| Filtering / accumulation | Enabled / enabled |
| Retrieval depth | 1000 |
| Embeddings | Precomputed MS MARCO SBERT, 768 dimensions |
| Gold threshold | TREC grade ≥2 |
| Qrels | DL19: 9,260; DL20: 11,386 judgments |
| Aggregation | Equal query weights within each dataset |

## 1. Research overview and pipeline

We compare raw BM25 rankings, feedback passages and expansion vocabulary across rounds, and examine whether convergence predicts later retrieval gains.

R0 uses the original query. In each subsequent round, ThinkQE selects five feedback passages from the preceding ranking, generates two expansions, accumulates them into the retrieval query and runs BM25 again. Filtering changes the LLM input, not which documents BM25 can retrieve.

| Script | Object analysed | Stage |
|---|---|---|
| 03 - Semantic similarity | Raw BM25 rankings | After retrieval |
| 04 - Gold-document reachability | Raw BM25 rankings | After retrieval |
| 05 - Document redundancy | Candidate rankings and accepted feedback | Before expansion |
| 06 - Filtering validation | Recorded feedback selection decisions | Before expansion |
| 07 - Query expansion | Parsed expansions and accumulated queries | After generation |
| 08 - Statistical analysis | Metrics from the preceding stages | Across stages |
| 09 - Future gains | Current features and next-round outcomes | Across iterations |

## 2. Main findings

The following tables use the same top-five metrics and scale as the report (nDCG@10 and proportions expressed on a 0–100 scale where marked). R0 is the unexpanded BM25 baseline.

### DL19

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| nDCG@10 (×100) | 50.58 | 65.91 | 66.93 | 67.36 |
| Overlap@5 (%) | — | 50.2 | 90.7 | 94.4 |
| Distinct-ID similarity@5 | — | .560 | .634 | .640 |
| New docs@5 | 5.00 | 2.49 | .37 | .16 |
| New gold@5 | 2.40 | 1.60 | .28 | .07 |
| Cumulative Recall@5 (%) | 11.4 | 17.9 | 19.3 | 20.1 |
| Lexical novelty (%) | — | 97.2 | 44.6 | 27.7 |
| Query words | — | 603 | 1298 | 1954 |
| Historical feedback repetition (%) | — | — | 0.0 | 58.6 |

### DL20

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| nDCG@10 (×100) | 47.96 | 66.81 | 66.51 | 67.66 |
| Overlap@5 (%) | — | 52.6 | 90.0 | 90.7 |
| Distinct-ID similarity@5 | — | .584 | .668 | .672 |
| New docs@5 | 5.00 | 2.37 | .46 | .30 |
| New gold@5 | 2.15 | 1.48 | .30 | .17 |
| Cumulative Recall@5 (%) | 15.8 | 26.2 | 27.7 | 28.8 |
| Lexical novelty (%) | — | 97.0 | 46.3 | 29.4 |
| Query words | — | 513 | 1073 | 1577 |
| Historical feedback repetition (%) | — | — | 0.0 | 57.4 |

Overlap and distinct-ID similarity rise, while historically unseen documents and lexical novelty become less common. About 82% (DL19) and 76% (DL20) of additional gold passages at depth five are found in R1. Meanwhile, queries grow roughly threefold and more than half of R3 feedback slots repeat earlier contexts. Conditional semantic novelty does not decrease monotonically.

Most net effectiveness improvement occurs in R1 (91.4% on DL19 and 95.7% on DL20), but DL20 still improves by 1.14 nDCG@10 points from R2 to R3 (Holm-adjusted p = .0384).

None of the 130 valid TREC future-gain correlations survives Holm correction. Across TREC and BRIGHT, none of 196 valid correlations or 24 exploratory nonlinear group tests is significant after the respective corrections. The results do not establish that these signals reliably predict effectiveness gains. The observed diminishing returns instead motivate examining potential computational savings through [stopping oracles](../query_difficulty_analysis/README.md).

New gold@5 counts judged-relevant passages not retrieved at depth five in any earlier round; cumulative Recall@5 uses the union of rankings through the current round. Deeper-cutoff results (@10, @100 and @1000) remain in [gold-document reachability](#gold-document-reachability-04).

## Accumulation ablation

We disable historical expansion accumulation while retaining redundancy filtering and the other generation settings. The differences below are no accumulation minus standard ThinkQE; R1 is omitted because accumulation first takes effect from R2.

| Metric | DL19 R2 | DL19 R3 | DL20 R2 | DL20 R3 |
|---|---:|---:|---:|---:|
| Overlap@5 (pp) | −10.2\* | −12.1\* | −12.2\* | −7.8\* |
| New docs@5 | +.44 | +.28 | +.50\* | +.19 |
| Cross-round similarity | −.010 | −.020\* | −.018 | −.012 |
| Distinct-ID similarity | −.002 | −.014 | −.012 | −.008 |
| nDCG@10 (points) | +.65 | −.02 | −1.45 | −2.12\* |
| Query words (relative %) | −50.5 | −66.2 | −46.6 | −68.0 |

\* Holm-adjusted p < .05 within each dataset and metric family. pp = percentage points. Query length is descriptive.

Disabling accumulation reduces ranking overlap on both datasets and shortens final queries by about two-thirds. DL20 also discovers significantly more new documents at R2, but its final nDCG@10 decreases significantly (adjusted p = .0435). No significant final effectiveness difference is detected on DL19. Only DL19 R3 cross-round similarity decreases significantly; distinct-ID similarity does not differ significantly on either dataset.

Removing historical expansions therefore appears to encourage document exploration, potentially at the cost of ranking quality. The experiment is exploratory: it uses one seed and independently generated expansions. BRIGHT was not evaluated in this ablation due to computational constraints.

[Full ablation results, figures, validation and extraction procedure](extensions/accumulation_ablation/README.md).

<a id="3-main-figure"></a>

## 3. Additional overview figure

<details>
<summary>Show the combined retrieval dynamics figure</summary>

<!-- retrieval-figure: publication/retrieval_dynamics_combined.png -->
![Overview of retrieval dynamics](figures/main/retrieval_dynamics_combined.png)

*Additional visual overview of comparative retrieval dynamics for DL19, DL20 and BRIGHT using Qwen3.6, seed 0. Error bars represent pointwise 95% bootstrap confidence intervals.*
<!-- /retrieval-figure -->

</details>

## 4. Detailed results

Supporting tables, diagnostics and deeper retrieval cutoffs (supplementary to the report). Expand each section to inspect numerical results.

### Official retrieval effectiveness (07b-08)

<details>
<summary>Show results and details</summary>

| dataset | cutoff | metric | R0 | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- | --- |
| dl19 | 5.0 | ndcg_at_5 | 0.5278 [0.4466, 0.6105] | 0.6846 [0.6081, 0.7570] | 0.6882 [0.6076, 0.7641] | 0.6877 [0.6087, 0.7626] |
| dl19 | 10.0 | ndcg_at_10 | 0.5058 [0.4282, 0.5800] | 0.6591 [0.5878, 0.7282] | 0.6693 [0.5943, 0.7421] | 0.6736 [0.5991, 0.7446] |
| dl20 | 5.0 | ndcg_at_5 | 0.5067 [0.4337, 0.5797] | 0.6932 [0.6266, 0.7575] | 0.7022 [0.6365, 0.7648] | 0.7145 [0.6501, 0.7757] |
| dl20 | 10.0 | ndcg_at_10 | 0.4796 [0.4094, 0.5477] | 0.6681 [0.6040, 0.7279] | 0.6651 [0.6025, 0.7243] | 0.6766 [0.6149, 0.7332] |

#### Paired effectiveness comparisons

| dataset | metric | round_a | round_b | mean_difference | difference_ci_lower | difference_ci_upper | cohens_dz | p_value | p_value_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dl19 | ndcg_at_5 | 0 | 1 | 0.15677 | 0.09815 | 0.22429 | 0.74337 | 0.0001 | 0.0008 |
| dl19 | ndcg_at_5 | 1 | 2 | 0.00362 | -0.01409 | 0.02197 | 0.0612 | 0.70273 | 1.0 |
| dl19 | ndcg_at_5 | 2 | 3 | -0.00051 | -0.01008 | 0.00995 | -0.0153 | 0.92671 | 1.0 |
| dl19 | ndcg_at_5 | 0 | 3 | 0.15988 | 0.0959 | 0.23105 | 0.70065 | 0.0001 | 0.0008 |
| dl19 | ndcg_at_10 | 0 | 1 | 0.15329 | 0.10283 | 0.20943 | 0.84417 | 0.0001 | 0.0008 |
| dl19 | ndcg_at_10 | 1 | 2 | 0.01021 | -0.00233 | 0.02315 | 0.2378 | 0.12369 | 0.49475 |
| dl19 | ndcg_at_10 | 2 | 3 | 0.00429 | -0.00137 | 0.01049 | 0.21297 | 0.17158 | 0.51475 |
| dl19 | ndcg_at_10 | 0 | 3 | 0.16779 | 0.11382 | 0.22556 | 0.8865 | 0.0001 | 0.0008 |
| dl20 | ndcg_at_5 | 0 | 1 | 0.18657 | 0.11668 | 0.25577 | 0.72343 | 0.0001 | 0.0008 |
| dl20 | ndcg_at_5 | 1 | 2 | 0.00896 | -0.0109 | 0.02997 | 0.11518 | 0.40746 | 0.81492 |
| dl20 | ndcg_at_5 | 2 | 3 | 0.01228 | -0.00184 | 0.02703 | 0.22508 | 0.11009 | 0.33027 |
| dl20 | ndcg_at_5 | 0 | 3 | 0.20781 | 0.13794 | 0.27944 | 0.77925 | 0.0001 | 0.0008 |
| dl20 | ndcg_at_10 | 0 | 1 | 0.18847 | 0.13073 | 0.2458 | 0.87481 | 0.0001 | 0.0008 |
| dl20 | ndcg_at_10 | 1 | 2 | -0.00299 | -0.01978 | 0.01396 | -0.04726 | 0.72673 | 0.81492 |
| dl20 | ndcg_at_10 | 2 | 3 | 0.01144 | 0.00312 | 0.02038 | 0.35593 | 0.0096 | 0.0384 |
| dl20 | ndcg_at_10 | 0 | 3 | 0.19693 | 0.13578 | 0.25836 | 0.84883 | 0.0001 | 0.0008 |

Most net nDCG improvement occurs in the first expansion. Later gains vary across queries; DL20 has a significant R2-to-R3 nDCG@10 gain.

</details>

### Future-gain associations (09)

<details>
<summary>Show results and details</summary>

#### DL19

| dataset | current_round | feature | outcome | n_valid_queries | spearman_rho | ci_lower | ci_upper | p_value | p_value_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dl19 | 2 | cross_distinct_ids | future_ndcg_gain | 43 | -0.30877 | -0.55158 | -0.01174 | 0.0458 | 1.0 |
| dl19 | 2 | cross_similarity | future_ndcg_gain | 43 | -0.30862 | -0.55451 | -0.01242 | 0.0485 | 1.0 |
| dl19 | 1 | new_expansion_terms | future_new_gold_at_5 | 43 | -0.29159 | -0.55417 | 0.0171 | 0.05679 | 1.0 |
| dl19 | 2 | within_similarity | future_ndcg_gain | 43 | -0.288 | -0.53263 | 0.00016 | 0.06479 | 1.0 |
| dl19 | 1 | lexical_novelty | future_new_gold_at_5 | 43 | -0.28486 | -0.55611 | 0.03752 | 0.07059 | 1.0 |
| dl19 | 2 | inspected_candidates | future_new_gold_at_1000 | 43 | -0.2493 | -0.44617 | -0.06984 | 0.14469 | 1.0 |
| dl19 | 2 | rejection_rate | future_new_gold_at_1000 | 43 | -0.2493 | -0.44737 | -0.06986 | 0.14729 | 1.0 |
| dl19 | 1 | bm25_previous_round_jaccard | future_new_gold_at_5 | 43 | 0.2271 | -0.124 | 0.52847 | 0.14039 | 1.0 |
| dl19 | 2 | lexical_novelty | future_new_gold_at_1000 | 43 | -0.22247 | -0.39398 | -0.11198 | 0.17088 | 1.0 |
| dl19 | 2 | overlap | future_new_gold_at_5 | 43 | 0.2174 | 0.11066 | 0.34749 | 0.27477 | 1.0 |

#### DL20

| dataset | current_round | feature | outcome | n_valid_queries | spearman_rho | ci_lower | ci_upper | p_value | p_value_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dl20 | 2 | semantic_novelty | future_new_gold_at_5 | 24 | -0.31851 | -0.58691 | 0.04368 | 0.14519 | 1.0 |
| dl20 | 1 | semantic_novelty | future_new_gold_at_1000 | 49 | 0.24661 | -0.05997 | 0.49844 | 0.08869 | 1.0 |
| dl20 | 1 | cross_similarity | future_new_gold_at_1000 | 54 | -0.23821 | -0.44928 | 0.00478 | 0.08589 | 1.0 |
| dl20 | 2 | lexical_novelty | future_new_gold_at_1000 | 54 | -0.23723 | -0.4086 | -0.03614 | 0.08219 | 1.0 |
| dl20 | 1 | overlap | future_new_gold_at_1000 | 54 | -0.22997 | -0.46303 | 0.05261 | 0.09929 | 1.0 |
| dl20 | 1 | new_documents | future_new_gold_at_1000 | 54 | 0.22997 | -0.04158 | 0.46383 | 0.09929 | 1.0 |
| dl20 | 2 | bm25_previous_round_jaccard | future_new_gold_at_1000 | 54 | 0.22859 | 0.03007 | 0.40791 | 0.09989 | 1.0 |
| dl20 | 1 | cross_distinct_ids | future_new_gold_at_1000 | 54 | -0.22185 | -0.42962 | 0.01974 | 0.10669 | 1.0 |
| dl20 | 1 | within_similarity | future_new_gold_at_1000 | 54 | -0.21426 | -0.4226 | 0.02321 | 0.11739 | 1.0 |
| dl20 | 2 | new_documents | future_new_gold_at_1000 | 54 | 0.21261 | -0.05401 | 0.4298 | 0.14219 | 1.0 |

Overall, no valid correlation survives Holm correction. Aggregate convergence does not establish reliable query-level prediction.

</details>

### Nonlinear convergence diagnostics

<details>
<summary>Show results and details</summary>

The original future-gain analysis evaluates monotonic associations
using Spearman correlations and permutation tests. To investigate
whether nonlinear group differences reveal additional information,
we complement it with exploratory convergence diagnostics across
DL19, DL20 and BRIGHT.

#### Methodology

For R1 and R2, queries are grouped according to current-round:

- Top-five document overlap.
- Lexical novelty.
- Conditional semantic novelty.
- Joint overlap and lexical novelty.

Individual features are grouped using quantile-based bins, allowing
fewer groups when tied values prevent distinct quantile boundaries.
The joint analysis uses median splits to construct four groups.

The outcome is next-round nDCG@10 gain:

- R1 features: nDCG@10(R2) minus nDCG@10(R1).
- R2 features: nDCG@10(R3) minus nDCG@10(R2).

Kruskal-Wallis tests compare future-gain distributions across
eligible groups, requiring at least five observations per group.
The analysis reports the rank-based effect size
max(0, (H-k+1)/(n-k)), where H is the test statistic,
k is the number of eligible groups, and n is their sample size.

Holm correction is applied separately within each dataset,
across eight tests per dataset. BRIGHT tests use pooled query-level
observations and do not adjust for domain composition.

#### Statistical results

| Dataset | Queries | Query-round observations | Tests | Holm-significant |
|---|---:|---:|---:|---:|
| DL19 | 43 | 86 | 8 | 0 |
| DL20 | 54 | 108 | 8 | 0 |
| BRIGHT | 749 | 1498 | 8 | 0 |
| Total | 846 | 1692 | 24 | 0 |

Selected exploratory results:

| Dataset | Round | Feature | Raw p | Holm p |
|---|---|---|---:|---:|
| DL19 | R1 | Overlap | 0.0377 | 0.3014 |
| BRIGHT | R1 | Conditional semantic novelty | 0.0167 | 0.1339 |

Neither association survives correction. The BRIGHT semantic
novelty result also has a small rank-based effect size (0.0085).

#### Conditional semantic novelty coverage

Semantic novelty is undefined when no historically new
documents are retrieved.

| Dataset | R1 valid queries | R2 valid queries |
|---|---:|---:|
| DL19 | 40/43 (93.0%) | 14/43 (32.6%) |
| DL20 | 49/54 (90.7%) | 24/54 (44.4%) |
| BRIGHT | 728/749 (97.2%) | 320/749 (42.7%) |

The declining coverage limits the usefulness of conditional
semantic novelty as a universally available stopping signal.
For DL19 at R2, only ten observations enter the semantic
novelty group test after excluding undersized groups.

#### Interpretation

| Analysis | Valid tests | Holm-significant |
|---|---:|---:|
| Original future-gain correlations | 196 | 0 |
| Nonlinear convergence diagnostics | 24 | 0 |

Neither analysis establishes statistically robust associations
between the examined convergence signals and subsequent gains.

These are separate exploratory testing families, not a single
jointly corrected family of 220 tests. The diagnostics do not
establish the absence of predictive relationships or evaluate
held-out stopping policies. Small TREC sample sizes, tied values,
conditional feature availability, domain composition and the
single API seed limit interpretation.

The complementary [BRIGHT domain-level analysis](../retrieval_dynamics_bright/README.md#domain-level-retrieval-dynamics)
establishes significant retrieval convergence within all seven
domains, but does not test domain-specific future-gain prediction.

#### Reproducibility

- [Analysis script](extensions/convergence_diagnostics/convergence_diagnostics.py)
- [Group summaries](extensions/convergence_diagnostics/convergence_group_summary.csv)
- [Statistical tests](extensions/convergence_diagnostics/convergence_statistical_tests.csv)
- [Feature coverage](extensions/convergence_diagnostics/convergence_feature_coverage.csv)
- [Domain composition](extensions/convergence_diagnostics/convergence_domain_composition.csv)

Snellius directory:

`/scratch-shared/scur0915/retrieval_analysis_extensions/convergence_diagnostics`

The diagnostics reuse the existing future-gain query-level CSVs.

</details>

### Raw ranking similarity (03)

<details>
<summary>Show results and details</summary>

| dataset | cutoff | metric | R0 | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- | --- |
| dl19 | 5.0 | cross_distinct_ids | - | 0.5595 [0.5140, 0.6036] | 0.6344 [0.5896, 0.6794] | 0.6395 [0.5935, 0.6830] |
| dl19 | 5.0 | cross_similarity | - | 0.6026 [0.5608, 0.6432] | 0.7010 [0.6655, 0.7369] | 0.7072 [0.6685, 0.7440] |
| dl19 | 5.0 | gold_hits | 2.3953 [1.9302, 2.8605] | 3.1163 [2.6279, 3.5814] | 3.1163 [2.6047, 3.6047] | 3.1395 [2.6279, 3.6047] |
| dl19 | 5.0 | gold_recall_at_5 | 0.1137 [0.0702, 0.1709] | 0.1554 [0.1040, 0.2191] | 0.1554 [0.1022, 0.2180] | 0.1616 [0.1061, 0.2272] |
| dl19 | 5.0 | gold_similarity | 0.4762 [0.4331, 0.5179] | 0.5363 [0.4942, 0.5750] | 0.5356 [0.4925, 0.5748] | 0.5363 [0.4944, 0.5738] |
| dl19 | 5.0 | new_documents | 5.0000 [5.0000, 5.0000] | 2.4884 [2.0698, 2.9070] | 0.3721 [0.2093, 0.5581] | 0.1628 [0.0465, 0.3023] |
| dl19 | 5.0 | overlap | - | 0.5023 [0.4186, 0.5860] | 0.9070 [0.8698, 0.9442] | 0.9442 [0.9116, 0.9721] |
| dl19 | 5.0 | precision_at_5 | 0.4791 [0.3860, 0.5721] | 0.6233 [0.5256, 0.7163] | 0.6233 [0.5209, 0.7209] | 0.6279 [0.5256, 0.7256] |
| dl19 | 5.0 | semantic_novelty | - | 0.3018 [0.2601, 0.3471] | 0.2707 [0.2195, 0.3233] | 0.3005 [0.1884, 0.4378] |
| dl19 | 5.0 | within_similarity | 0.5648 [0.5143, 0.6130] | 0.6373 [0.5914, 0.6827] | 0.6393 [0.5928, 0.6844] | 0.6404 [0.5950, 0.6832] |
| dl20 | 5.0 | cross_distinct_ids | - | 0.5842 [0.5399, 0.6294] | 0.6680 [0.6327, 0.7029] | 0.6717 [0.6352, 0.7072] |
| dl20 | 5.0 | cross_similarity | - | 0.6248 [0.5839, 0.6652] | 0.7271 [0.6972, 0.7558] | 0.7312 [0.7007, 0.7598] |
| dl20 | 5.0 | gold_hits | 2.1481 [1.7037, 2.6111] | 3.0926 [2.6481, 3.5185] | 3.1481 [2.7037, 3.5741] | 3.2222 [2.7963, 3.6296] |
| dl20 | 5.0 | gold_recall_at_5 | 0.1580 [0.1108, 0.2109] | 0.2372 [0.1798, 0.3004] | 0.2427 [0.1809, 0.3099] | 0.2516 [0.1916, 0.3173] |
| dl20 | 5.0 | gold_similarity | 0.4991 [0.4584, 0.5391] | 0.5607 [0.5245, 0.5960] | 0.5600 [0.5219, 0.5962] | 0.5613 [0.5254, 0.5970] |
| dl20 | 5.0 | new_documents | 5.0000 [5.0000, 5.0000] | 2.3704 [2.0000, 2.7222] | 0.4630 [0.3329, 0.6111] | 0.2963 [0.1481, 0.4630] |
| dl20 | 5.0 | overlap | - | 0.5259 [0.4519, 0.5963] | 0.9000 [0.8704, 0.9296] | 0.9074 [0.8741, 0.9370] |
| dl20 | 5.0 | precision_at_5 | 0.4296 [0.3407, 0.5185] | 0.6185 [0.5296, 0.7037] | 0.6296 [0.5444, 0.7148] | 0.6444 [0.5593, 0.7259] |
| dl20 | 5.0 | semantic_novelty | - | 0.2820 [0.2495, 0.3153] | 0.2331 [0.1664, 0.3043] | 0.2615 [0.1964, 0.3209] |
| dl20 | 5.0 | within_similarity | 0.5684 [0.5198, 0.6156] | 0.6672 [0.6305, 0.7035] | 0.6740 [0.6385, 0.7090] | 0.6741 [0.6357, 0.7111] |

Across retrieval rounds, raw rankings become increasingly similar even when identical-ID comparisons are excluded. New IDs become rare; conditional novelty is not necessarily monotonic.

</details>

### Lexical novelty and accumulation (07)

<details>
<summary>Show results and details</summary>

| dataset | cutoff | metric | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- |
| dl19 | - | bm25_new_terms | 194.6744 [171.8140, 218.1628] | 101.2326 [87.2791, 116.1860] | 59.9535 [49.9535, 70.8843] |
| dl19 | - | bm25_previous_round_jaccard | 0.0329 [0.0271, 0.0395] | 0.6670 [0.6421, 0.6915] | 0.8390 [0.8215, 0.8565] |
| dl19 | - | bm25_query_words | 603.1163 [523.6744, 687.6983] | 1297.5814 [1133.6721, 1470.0983] | 1954.2558 [1702.0459, 2223.5860] |
| dl19 | - | bm25_removed_terms | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] |
| dl19 | - | bm25_unique_terms | 200.0698 [176.6273, 224.2558] | 301.3023 [267.4419, 335.2576] | 361.2558 [319.4884, 405.6988] |
| dl19 | - | expansion_words | 455.2326 [394.6738, 518.8448] | 520.6977 [452.4186, 589.8390] | 492.9767 [416.5105, 574.8395] |
| dl19 | - | lexical_novelty | 0.9721 [0.9660, 0.9774] | 0.4456 [0.4204, 0.4703] | 0.2767 [0.2519, 0.3016] |
| dl19 | - | new_expansion_terms | 194.6744 [172.0698, 218.4192] | 101.2326 [87.2326, 116.2797] | 59.9535 [49.5116, 71.1169] |
| dl19 | - | original_query_jaccard | 0.0277 [0.0225, 0.0336] | 0.0250 [0.0200, 0.0307] | 0.0270 [0.0215, 0.0332] |
| dl19 | - | previous_expansion_jaccard | - | 0.4098 [0.3910, 0.4281] | 0.4270 [0.4073, 0.4454] |
| dl19 | - | repeated_expansion_terms | 4.5116 [4.0465, 4.9535] | 121.9535 [108.0000, 136.0471] | 147.9535 [129.5116, 167.5122] |
| dl19 | - | unique_expansion_terms | 199.1860 [175.9302, 223.4419] | 223.1860 [197.7442, 249.9541] | 207.9070 [181.1860, 236.8843] |
| dl20 | - | bm25_new_terms | 177.2037 [157.3514, 197.8148] | 88.6296 [76.9806, 101.3519] | 53.0370 [45.8514, 60.5370] |
| dl20 | - | bm25_previous_round_jaccard | 0.0396 [0.0336, 0.0462] | 0.6737 [0.6441, 0.7025] | 0.8358 [0.8184, 0.8526] |
| dl20 | - | bm25_query_words | 512.5370 [449.4241, 576.9838] | 1072.8519 [947.2940, 1207.2810] | 1576.7778 [1391.0296, 1762.8912] |
| dl20 | - | bm25_removed_terms | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] |
| dl20 | - | bm25_unique_terms | 183.2037 [163.6847, 204.0185] | 271.8333 [244.2958, 299.7417] | 324.8704 [294.4806, 356.1852] |
| dl20 | - | expansion_words | 387.5556 [341.1292, 436.2968] | 421.5000 [366.0731, 480.9264] | 379.3889 [334.4620, 425.4083] |
| dl20 | - | lexical_novelty | 0.9703 [0.9653, 0.9750] | 0.4630 [0.4333, 0.4921] | 0.2936 [0.2694, 0.3180] |
| dl20 | - | new_expansion_terms | 177.2037 [157.9259, 197.5750] | 88.6296 [76.8144, 101.3148] | 53.0370 [46.0000, 60.6856] |
| dl20 | - | original_query_jaccard | 0.0293 [0.0247, 0.0341] | 0.0275 [0.0232, 0.0319] | 0.0299 [0.0250, 0.0352] |
| dl20 | - | previous_expansion_jaccard | - | 0.3679 [0.3497, 0.3866] | 0.3975 [0.3806, 0.4145] |
| dl20 | - | repeated_expansion_terms | 4.5185 [3.9444, 5.0926] | 100.8519 [89.1481, 113.0560] | 124.9074 [112.0736, 137.8889] |
| dl20 | - | unique_expansion_terms | 181.7222 [162.0556, 201.9269] | 189.4815 [169.0926, 211.3333] | 177.9444 [160.3148, 196.1296] |

As expansions accumulate, query length increases while the proportion of new vocabulary decreases. Growing vocabulary history contributes to this pattern; it is not evidence of a causal filter effect.

</details>

### Gold-document reachability (04)

<details>
<summary>Show results and details</summary>

| dataset | cutoff | metric | R0 | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- | --- |
| dl19 | 5.0 | cumulative_gold | 2.3953 [1.9302, 2.8605] | 4.0000 [3.3023, 4.7209] | 4.2791 [3.5116, 5.0930] | 4.3488 [3.5581, 5.1860] |
| dl19 | 5.0 | cumulative_recall | 0.1137 [0.0707, 0.1708] | 0.1787 [0.1223, 0.2440] | 0.1926 [0.1325, 0.2623] | 0.2005 [0.1385, 0.2733] |
| dl19 | 5.0 | current_gold | 2.3953 [1.9302, 2.8605] | 3.1163 [2.6279, 3.6047] | 3.1163 [2.6047, 3.6047] | 3.1395 [2.6279, 3.6279] |
| dl19 | 5.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.8837 [0.5581, 1.2558] | 0.3023 [0.1395, 0.4884] | 0.1395 [0.0465, 0.2558] |
| dl19 | 5.0 | new_gold | 2.3953 [1.9535, 2.8605] | 1.6047 [1.1628, 2.0698] | 0.2791 [0.1395, 0.4419] | 0.0698 [0.0000, 0.1628] |
| dl19 | 5.0 | recall | 0.1137 [0.0700, 0.1709] | 0.1554 [0.1035, 0.2171] | 0.1554 [0.1016, 0.2190] | 0.1616 [0.1059, 0.2271] |
| dl19 | 5.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0233 [0.0000, 0.0698] | 0.0930 [0.0233, 0.1860] |
| dl19 | 5.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 1.5116 [1.1395, 1.8837] | 2.8140 [2.3721, 3.2558] | 2.9767 [2.5116, 3.4192] |
| dl19 | 10.0 | cumulative_gold | 4.1163 [3.3023, 4.9535] | 6.5581 [5.3721, 7.7907] | 6.7674 [5.5116, 8.0698] | 6.9070 [5.6512, 8.3023] |
| dl19 | 10.0 | cumulative_recall | 0.1751 [0.1189, 0.2400] | 0.2636 [0.2000, 0.3345] | 0.2757 [0.2088, 0.3498] | 0.2796 [0.2122, 0.3545] |
| dl19 | 10.0 | current_gold | 4.1163 [3.3023, 4.9767] | 5.5116 [4.6047, 6.4186] | 5.5581 [4.6047, 6.4884] | 5.6512 [4.7674, 6.5581] |
| dl19 | 10.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 1.0465 [0.6512, 1.5116] | 0.3256 [0.1163, 0.6279] | 0.1628 [0.0465, 0.3023] |
| dl19 | 10.0 | new_gold | 4.1163 [3.3023, 5.0000] | 2.4419 [1.7907, 3.1628] | 0.2093 [0.0698, 0.3953] | 0.1395 [0.0465, 0.2558] |
| dl19 | 10.0 | recall | 0.1751 [0.1192, 0.2412] | 0.2358 [0.1724, 0.3061] | 0.2455 [0.1773, 0.3204] | 0.2501 [0.1816, 0.3262] |
| dl19 | 10.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.1628 [0.0233, 0.3488] | 0.1163 [0.0233, 0.2326] |
| dl19 | 10.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 3.0698 [2.4186, 3.7442] | 5.1860 [4.3023, 6.0930] | 5.3953 [4.5116, 6.2791] |
| dl19 | 100.0 | cumulative_gold | 19.6744 [13.5116, 26.9070] | 27.6047 [19.6047, 36.4419] | 28.0698 [19.9302, 37.3494] | 28.3488 [20.0924, 37.5581] |
| dl19 | 100.0 | cumulative_recall | 0.4910 [0.3993, 0.5844] | 0.6466 [0.5611, 0.7300] | 0.6514 [0.5662, 0.7343] | 0.6540 [0.5686, 0.7379] |
| dl19 | 100.0 | current_gold | 19.6744 [13.5110, 26.8378] | 26.1628 [18.8599, 34.3256] | 26.3023 [18.9070, 34.7907] | 26.3488 [18.8372, 34.6279] |
| dl19 | 100.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 1.4419 [0.6977, 2.2791] | 0.7209 [0.4186, 1.0698] | 0.3721 [0.1395, 0.6744] |
| dl19 | 100.0 | new_gold | 19.6744 [13.3483, 26.8140] | 7.9302 [5.1163, 11.0698] | 0.4651 [0.2093, 0.7674] | 0.2791 [0.1163, 0.4884] |
| dl19 | 100.0 | recall | 0.4910 [0.4005, 0.5842] | 0.6318 [0.5433, 0.7204] | 0.6300 [0.5425, 0.7183] | 0.6257 [0.5393, 0.7093] |
| dl19 | 100.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.3953 [0.1163, 0.7442] | 0.1395 [0.0465, 0.2558] |
| dl19 | 100.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 18.2326 [12.6512, 24.6977] | 25.4419 [18.1163, 33.6047] | 25.9302 [18.6512, 34.1634] |
| dl19 | 1000.0 | cumulative_gold | 40.6744 [26.8134, 56.9767] | 49.6512 [33.9302, 67.8140] | 50.0698 [34.0459, 67.6047] | 50.1163 [34.4878, 67.7448] |
| dl19 | 1000.0 | cumulative_recall | 0.7501 [0.6619, 0.8325] | 0.8956 [0.8344, 0.9462] | 0.9021 [0.8425, 0.9507] | 0.9025 [0.8431, 0.9524] |
| dl19 | 1000.0 | current_gold | 40.6744 [26.9767, 56.6523] | 48.9535 [33.2087, 66.4419] | 49.2791 [33.4174, 66.8384] | 49.1163 [33.6047, 66.3023] |
| dl19 | 1000.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.6977 [0.0465, 1.6279] | 0.4651 [0.1163, 0.9767] | 0.3256 [0.0698, 0.6512] |
| dl19 | 1000.0 | new_gold | 40.6744 [26.3256, 56.4419] | 8.9767 [4.1622, 15.6285] | 0.4186 [0.1628, 0.7209] | 0.0465 [0.0000, 0.1163] |
| dl19 | 1000.0 | recall | 0.7501 [0.6619, 0.8336] | 0.8871 [0.8272, 0.9391] | 0.8906 [0.8292, 0.9409] | 0.8895 [0.8290, 0.9405] |
| dl19 | 1000.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.3721 [0.0000, 0.9767] | 0.1163 [0.0233, 0.2093] |
| dl19 | 1000.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 39.9767 [26.3488, 55.7907] | 48.4884 [33.0924, 65.9302] | 48.9535 [33.4180, 66.2337] |
| dl20 | 5.0 | cumulative_gold | 2.1481 [1.7037, 2.5926] | 3.6296 [3.0926, 4.1852] | 3.9259 [3.3519, 4.5185] | 4.0926 [3.5185, 4.6852] |
| dl20 | 5.0 | cumulative_recall | 0.1580 [0.1116, 0.2108] | 0.2618 [0.2014, 0.3253] | 0.2770 [0.2153, 0.3414] | 0.2877 [0.2264, 0.3534] |
| dl20 | 5.0 | current_gold | 2.1481 [1.7037, 2.5926] | 3.0926 [2.6481, 3.5185] | 3.1481 [2.7222, 3.5741] | 3.2222 [2.7963, 3.6481] |
| dl20 | 5.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.5370 [0.3333, 0.7778] | 0.2593 [0.1481, 0.3889] | 0.2037 [0.0926, 0.3148] |
| dl20 | 5.0 | new_gold | 2.1481 [1.7222, 2.5926] | 1.4815 [1.1481, 1.8333] | 0.2963 [0.1852, 0.4259] | 0.1667 [0.0556, 0.2778] |
| dl20 | 5.0 | recall | 0.1580 [0.1099, 0.2094] | 0.2372 [0.1792, 0.3008] | 0.2427 [0.1816, 0.3082] | 0.2516 [0.1923, 0.3158] |
| dl20 | 5.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0185 [0.0000, 0.0556] | 0.1111 [0.0370, 0.2037] |
| dl20 | 5.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 1.6111 [1.2778, 1.9630] | 2.8333 [2.4259, 3.2222] | 2.9444 [2.5370, 3.3704] |
| dl20 | 10.0 | cumulative_gold | 3.5000 [2.8148, 4.2037] | 5.5185 [4.7037, 6.3519] | 5.7963 [4.9630, 6.6852] | 5.8704 [5.0185, 6.7407] |
| dl20 | 10.0 | cumulative_recall | 0.2467 [0.1830, 0.3188] | 0.3675 [0.2928, 0.4451] | 0.3824 [0.3079, 0.4584] | 0.3855 [0.3106, 0.4661] |
| dl20 | 10.0 | current_gold | 3.5000 [2.8148, 4.2222] | 5.1296 [4.3889, 5.8889] | 5.0185 [4.2593, 5.7593] | 5.1111 [4.3519, 5.8704] |
| dl20 | 10.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.3889 [0.1667, 0.6296] | 0.4074 [0.2407, 0.5741] | 0.0556 [0.0000, 0.1481] |
| dl20 | 10.0 | new_gold | 3.5000 [2.7963, 4.2222] | 2.0185 [1.5370, 2.5000] | 0.2778 [0.1481, 0.4259] | 0.0741 [0.0185, 0.1481] |
| dl20 | 10.0 | recall | 0.2467 [0.1808, 0.3193] | 0.3564 [0.2807, 0.4399] | 0.3453 [0.2745, 0.4219] | 0.3499 [0.2776, 0.4257] |
| dl20 | 10.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0185 [0.0000, 0.0556] | 0.0741 [0.0185, 0.1481] |
| dl20 | 10.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 3.1111 [2.4815, 3.7778] | 4.7222 [4.0185, 5.4630] | 4.9630 [4.2222, 5.7037] |
| dl20 | 100.0 | cumulative_gold | 11.3519 [8.7778, 14.1486] | 16.0556 [12.7037, 19.6852] | 16.3889 [12.9074, 20.2037] | 16.5370 [13.0185, 20.2412] |
| dl20 | 100.0 | cumulative_recall | 0.5599 [0.4683, 0.6490] | 0.7339 [0.6515, 0.8103] | 0.7398 [0.6613, 0.8162] | 0.7418 [0.6604, 0.8181] |
| dl20 | 100.0 | current_gold | 11.3519 [8.8144, 14.1481] | 15.6296 [12.2963, 19.1671] | 15.7407 [12.3704, 19.3889] | 15.7037 [12.3514, 19.2597] |
| dl20 | 100.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.4259 [0.1481, 0.7778] | 0.2963 [0.1111, 0.5185] | 0.2407 [0.1111, 0.4074] |
| dl20 | 100.0 | new_gold | 11.3519 [8.8333, 14.1667] | 4.7037 [2.9074, 6.7593] | 0.3333 [0.1296, 0.5741] | 0.1481 [0.0185, 0.3333] |
| dl20 | 100.0 | recall | 0.5599 [0.4672, 0.6512] | 0.7239 [0.6409, 0.8018] | 0.7262 [0.6436, 0.8042] | 0.7166 [0.6338, 0.7944] |
| dl20 | 100.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0741 [0.0000, 0.1667] | 0.0556 [0.0000, 0.1296] |
| dl20 | 100.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 10.9259 [8.4815, 13.5926] | 15.3333 [12.2032, 18.8889] | 15.5000 [12.2032, 19.0185] |
| dl20 | 1000.0 | cumulative_gold | 19.0185 [14.3889, 24.0185] | 24.1481 [18.3704, 30.3894] | 24.4259 [18.4995, 30.7778] | 24.6111 [18.6667, 31.0005] |
| dl20 | 1000.0 | cumulative_recall | 0.7863 [0.7100, 0.8581] | 0.8908 [0.8356, 0.9377] | 0.8953 [0.8429, 0.9408] | 0.8977 [0.8441, 0.9431] |
| dl20 | 1000.0 | current_gold | 19.0185 [14.4815, 24.1111] | 24.0185 [18.3148, 30.3148] | 23.9630 [18.2222, 30.0741] | 24.1111 [18.2032, 30.5926] |
| dl20 | 1000.0 | lost_gold | 0.0000 [0.0000, 0.0000] | 0.1296 [0.0185, 0.2778] | 0.3519 [0.0370, 0.8889] | 0.0926 [0.0000, 0.2222] |
| dl20 | 1000.0 | new_gold | 19.0185 [14.3889, 24.1296] | 5.1296 [2.2593, 8.8704] | 0.2778 [0.0926, 0.5005] | 0.1852 [0.0370, 0.4259] |
| dl20 | 1000.0 | recall | 0.7863 [0.7079, 0.8575] | 0.8824 [0.8269, 0.9298] | 0.8849 [0.8261, 0.9344] | 0.8867 [0.8295, 0.9355] |
| dl20 | 1000.0 | recovered_gold | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 0.0185 [0.0000, 0.0556] | 0.0556 [0.0000, 0.1667] |
| dl20 | 1000.0 | retained_gold | 0.0000 [0.0000, 0.0000] | 18.8889 [14.2037, 23.9074] | 23.6667 [17.9630, 29.9819] | 23.8704 [18.1481, 30.0926] |

Most additional judged gold discovery occurs at R1. Results at depths 10–1000 supplement the report’s top-five analysis. Cumulative recall measures historical coverage, not the quality of a single ranking.

</details>

### Feedback filtering and redundancy (05-06)

<details>
<summary>Show results and details</summary>

| dataset | cutoff | metric | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- |
| dl19 | 5.0 | blacklist_rejections | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 3.0000 [2.4884, 3.4884] |
| dl19 | 5.0 | blacklist_size | 0.0000 [0.0000, 0.0000] | 3.0000 [2.4884, 3.4884] | 5.4419 [5.2093, 5.6744] |
| dl19 | 5.0 | context_repetition_rate | - | 0.0000 [0.0000, 0.0000] | 0.5860 [0.5209, 0.6465] |
| dl19 | 5.0 | inspected_candidates | 5.0000 [5.0000, 5.0000] | 8.0000 [7.4884, 8.4884] | 10.4419 [10.2093, 10.6744] |
| dl19 | 5.0 | new_blacklist_additions | 0.0000 [0.0000, 0.0000] | 3.0000 [2.4884, 3.5116] | 2.4419 [2.0233, 2.8372] |
| dl19 | 5.0 | new_context_passages | 5.0000 [5.0000, 5.0000] | 5.0000 [5.0000, 5.0000] | 2.0698 [1.7674, 2.3953] |
| dl19 | 5.0 | raw_top_k_history_overlap | - | 2.5116 [2.0930, 2.9302] | 4.5349 [4.3488, 4.7209] |
| dl19 | 5.0 | rejection_rate | 0.0000 [0.0000, 0.0000] | 0.3423 [0.2934, 0.3884] | 0.5185 [0.5075, 0.5293] |
| dl19 | 5.0 | repeated_historical_context | - | 0.0000 [0.0000, 0.0000] | 2.9302 [2.6047, 3.2558] |
| dl19 | 5.0 | repeated_previous_context | - | 0.0000 [0.0000, 0.0000] | 2.3488 [1.9535, 2.7442] |
| dl19 | 5.0 | total_rejected | 0.0000 [0.0000, 0.0000] | 3.0000 [2.4884, 3.4884] | 5.4419 [5.2093, 5.6744] |
| dl20 | 5.0 | blacklist_rejections | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 3.1481 [2.6852, 3.6111] |
| dl20 | 5.0 | blacklist_size | 0.0000 [0.0000, 0.0000] | 3.2037 [2.7593, 3.6481] | 5.5370 [5.3333, 5.7407] |
| dl20 | 5.0 | context_repetition_rate | - | 0.0000 [0.0000, 0.0000] | 0.5741 [0.5000, 0.6481] |
| dl20 | 5.0 | inspected_candidates | 5.0000 [5.0000, 5.0000] | 8.2037 [7.7593, 8.6481] | 10.4815 [10.2593, 10.7037] |
| dl20 | 5.0 | new_blacklist_additions | 0.0000 [0.0000, 0.0000] | 3.2037 [2.7407, 3.6481] | 2.3333 [1.9815, 2.7037] |
| dl20 | 5.0 | new_context_passages | 5.0000 [5.0000, 5.0000] | 5.0000 [5.0000, 5.0000] | 2.1296 [1.7778, 2.5000] |
| dl20 | 5.0 | raw_top_k_history_overlap | - | 2.6296 [2.2593, 3.0000] | 4.5000 [4.3519, 4.6481] |
| dl20 | 5.0 | rejection_rate | 0.0000 [0.0000, 0.0000] | 0.3599 [0.3190, 0.3990] | 0.5200 [0.5097, 0.5301] |
| dl20 | 5.0 | repeated_historical_context | - | 0.0000 [0.0000, 0.0000] | 2.8704 [2.5000, 3.2222] |
| dl20 | 5.0 | repeated_previous_context | - | 0.0000 [0.0000, 0.0000] | 2.4074 [2.0185, 2.7963] |
| dl20 | 5.0 | total_rejected | 0.0000 [0.0000, 0.0000] | 3.2037 [2.7407, 3.6481] | 5.4815 [5.2593, 5.7037] |

It is important to distinguish feedback selection from retrieval: filtering changes the former, not BM25 eligibility. Zero historical repetition at R2 coexists with high raw ranking overlap; repetition returns at R3 because accepted feedback is not fully blacklisted.

</details>

## 5. Mathematical definitions and statistical methodology

<details>
<summary>Show metric definitions and statistical methodology</summary>

### Notation and aggregation

| Symbol | Meaning |
|---|---|
| $q$ | Query (domain-scoped for BRIGHT) |
| $t$ | Retrieval round, 0 through 3 |
| $k$ | Evaluation cutoff |
| $K=5$ | Number of feedback passages requested |
| $m=2$ | Expansions per interaction |
| $D_t$ | Raw top-k document IDs for q at round t |
| $H_{t-1}$ | Union of raw top-k IDs in earlier rounds |
| $G$ | Judged gold document IDs for q |
| $F_t$ | Ordered feedback passage texts used to generate expansion t |
| $e_d$ | Embedding of document d |
| $s(a,b)$ | Cosine similarity of embeddings a and b |

All histories are query-specific. Retrieval histories are also cutoff-specific. Feedback lists preserve repeated slots; document-ID sets do not.

For any per-query metric $x(q,t)$, let $Q_t^x$ be the queries with a defined value at round $t$, and $n_t^x=|Q_t^x|$. The mean is calculated after computing the metric for each query:

$`\bar{x}_t=\frac{1}{n_t^x}\sum_{q\in Q_t^x}x(q,t)`$

Here $x$ is any count, similarity, ratio or effectiveness score. Undefined values are excluded, not treated as zero. For example, mean lexical novelty is the mean of per-query novelty ratios, not the ratio of total new terms to total unique terms.

DL19 and DL20 are averaged separately. Tables report mean [pointwise 95% confidence interval].

### Raw ranking similarity (03)

$$s(a,b)=\frac{e_a^\top e_b}{\|e_a\|_2\|e_b\|_2}$$

Embeddings are L2-normalised, so cosine similarity is a dot product.

$$S_{within}(t)=\frac{2}{k(k-1)}\sum_{i\lt j}s(d_i,d_j)$$

`within_similarity` averages unordered pairs within the same ranking, excluding self-comparisons.

$$S_{cross}(t)=\frac{1}{k^2}\sum_{a\in D_t}\sum_{b\in D_{t-1}}s(a,b)$$

`cross_similarity` includes all cross-round pairs. Define $P_t=\{(a,b):a\in D_t,b\in D_{t-1},a\ne b\}$.

$$S_{distinct}(t)=\frac{1}{|P_t|}\sum_{(a,b)\in P_t}s(a,b)$$

`cross_distinct_ids` excludes identical-ID pairs. For example, rankings [A,B,C,D,E] and [A,B,C,F,G] produce 25 all-pairs comparisons and 22 distinct-ID comparisons. This exclusion is an analytical operation, **not the ThinkQE redundancy filter**. Different IDs may contain identical text, and distinct-ID pairs need not involve historically new documents.

`gold_similarity` averages cosine similarities between retrieved and gold documents, excluding identical-ID pairs.

$$Overlap_t=\frac{|D_t\cap D_{t-1}|}{k},\qquad J_t=\frac{|D_t\cap D_{t-1}|}{|D_t\cup D_{t-1}|}$$

Overlap and Jaccard ignore rank order. Cross-round metrics are undefined at R0. Let $N_t=D_t\setminus H_{t-1}$; `new_documents` is $|N_t|$.

$$V_{sem}(t)=\frac{1}{|N_t|}\sum_{d\in N_t}(1-\max_{h\in H_{t-1}}s(d,h))$$

`semantic_novelty` is conditional on a nonempty new-document set and history. Undefined values are not automatically zeros. A decline in new-document counts need not imply a decline in conditional novelty.

Define $P_t^G=\{(a,b):a\in D_t,b\in G,a\ne b\}$. Gold similarity is $\sum_{(a,b)\in P_t^G}s(a,b)/|P_t^G|$ when defined. Precision is $|D_t\cap G|/k$. The number of new documents counts IDs, not text uniqueness.

### Gold-document reachability (04)

Let $A_t=D_t\cap G$ and $B_t=\bigcup_{j=0}^t A_j$, with empty initial history.

| Metric | Definition |
|---|---|
| Current gold / gold hits | $\lvert A_t\rvert$ |
| New gold | $\lvert A_t\setminus B_{t-1}\rvert$ |
| Retained gold | $\lvert A_t\cap A_{t-1}\rvert$ |
| Lost gold | $\lvert A_{t-1}\setminus A_t\rvert$ |
| Recovered gold | $\lvert (A_t\cap B_{t-1})\setminus A_{t-1}\rvert$ |
| Cumulative gold | $\lvert B_t\rvert$ |
| Remaining unseen gold | $\lvert G\setminus B_t\rvert$ |
| Precision | $\lvert A_t\rvert/k$ |
| Recall | $\lvert A_t\rvert/\lvert G\rvert$ |
| Cumulative recall | $\lvert B_t\rvert/\lvert G\rvert$ |

Recall is undefined when G is empty. Current = new + retained + recovered; previous current = retained + lost; cumulative increases by new gold. Cumulative recall is monotonic by construction. Cutoffs: 5, 10, 100, 1000.

### Feedback filtering and redundancy (05-06)

For expansion t, scan raw ranking R(t−1) in order. Reject a candidate if its exact passage text is already blacklisted, or if it occurs in raw top-K ranking R(t−2); in the latter case add it to the persistent blacklist. Stop when K passages are accepted or candidates are exhausted. At t=1 the history and blacklist are empty. With filtering disabled, select the raw top K directly.

The filter does not automatically blacklist every accepted passage. It tracks earlier raw top-K texts and encountered rejected texts, not all historical feedback. It also does not enforce within-context text deduplication.

Example (distinct letters represent distinct texts): R0 top five A,B,C,D,E; R1 ranking A,B,C,F,G,H,I,J. Expansion 2 receives F,G,H,I,J with filtering, or A,B,C,F,G without filtering. If R2 ranks A,B,C,F,G,H,I,J,D,K, expansion 3 with filtering can accept H,I,J,D,K: four previously presented passages. BM25 is never prohibited from retrieving blacklisted texts.

Let I be inspected candidates, J rejected candidates, L accepted slots and $U_{t-1}$ the set of earlier accepted feedback texts.

$$RejectionRate_t=J/I$$
$$ContextRepetition_t=\frac{\sum_{f\in F_t}\mathbf{1}[f\in U_{t-1}]}{L}$$

Here the sum counts slots, including repeated text occurrences. New context slots = L minus historical repeated slots. Previous-context repetition uses only F(t−1); ID-based repetition substitutes IDs for texts. Historical repetition is undefined at R1. Rates are averaged per query, not computed from aggregate counts. Inspected = rejected + accepted; rejected = existing blacklist rejections + new blacklist additions. Within-context duplicates = L minus number of unique texts.

Let $J_b$ count rejections of already blacklisted texts and $J_a$ count new blacklist additions. Then $J=J_b+J_a$, $I=L+J$. Blacklist size is the number of distinct texts in the persistent blacklist after selection. Raw top-K history overlap counts shared candidates in consecutive raw top-K lists used for selection, not accepted feedback. With $U_{t-1}$ the earlier feedback-text set, new context slots are $L-\sum_{f\in F_t}\mathbf{1}[f\in U_{t-1}]$.

### Lexical novelty and accumulation (07)

Let $E_t$ be the set of lowercased regex word tokens in the two parsed expansions at round t. Let $W_{t-1}$ contain original-query terms and all earlier expansion terms.

$$V_{lex}(t)=\frac{|E_t\setminus W_{t-1}|}{|E_t|}$$

New terms are the numerator; repeated terms are $|E_t\cap W_{t-1}|$. Jaccard comparisons use the original query or immediately previous expansion vocabulary. Accumulated BM25 query word count counts repeated tokens as well as unique terms; new/removed BM25 terms are set differences between consecutive queries. These are regex words, not Lucene analyser terms or LLM tokens. This metric uses unweighted vocabulary counts.

Let $T(z)$ be the ordered regex word-token list of text $z$, $O$ the original-query vocabulary, $z_{t,j}$ expansion $j$, and $b_t$ the recorded BM25 query. Define $B_t^{lex}=\mathrm{set}(T(b_t))$ (distinct from the gold history $B_t$).

| Metric | Per-query formula | Meaning |
|---|---|---|
| Expansion words | $\sum_{j=1}^{m}\vert T(z_{t,j})\vert $ | Total word occurrences across both expansions |
| Unique expansion terms | $\vert E_t\vert $ | Distinct current words |
| New expansion terms | $\vert E_t\setminus W_{t-1}\vert $ | Words absent from earlier vocabulary |
| Repeated expansion terms | $\vert E_t\cap W_{t-1}\vert $ | Previously seen words |
| Lexical novelty | $\vert E_t\setminus W_{t-1}\vert /\vert E_t\vert $ | Fraction of distinct words that are new |
| Original-query Jaccard | $J(E_t,O)$ | Vocabulary similarity to original query |
| Previous-expansion Jaccard | $J(E_t,E_{t-1})$ | Vocabulary similarity to previous expansion |
| BM25 query words | $\vert T(b_t)\vert $ | Total accumulated word occurrences |
| BM25 unique terms | $\vert B_t^{lex}\vert $ | Distinct accumulated words |
| BM25 new terms | $\vert B_t^{lex}\setminus B_{t-1}^{lex}\vert $ | Added vocabulary |
| BM25 removed terms | $\vert B_{t-1}^{lex}\setminus B_t^{lex}\vert $ | Removed vocabulary |
| BM25 previous-round Jaccard | $J(B_t^{lex},B_{t-1}^{lex})$ | Similarity of consecutive accumulated vocabularies |

Here $J(A,B)=|A\cap B|/|A\cup B|$. Previous-expansion Jaccard is undefined at R1.

### Official retrieval effectiveness (07b-08)

$$DCG@k=\sum_{i=1}^{k}\frac{rel_i}{\log_2(i+1)},\qquad nDCG@k=DCG@k/IDCG@k$$

Here i is rank, rel is the judged grade (unjudged treated as zero), and IDCG is the ideal DCG. Use official trec_eval conventions, including its zero-ideal handling and ranking/tie behaviour. Binary gold thresholds are separate from graded nDCG.

$$\Delta_t=nDCG@10(t+1)-nDCG@10(t)$$

Future outcomes also include next-round newly discovered gold counts at k=5 and 1000. Features from R1 and R2 are paired only with their next-round outcomes. Spearman correlation is Pearson correlation of average ranks, undefined for constant variables or insufficient valid observations. Fourteen features cover semantic similarity, overlap, new documents, feedback redundancy and lexical/accumulation measures.

### Statistical methodology and future gains (08-09)

Use query-level observations, pointwise 95% percentile bootstrap intervals (10,000 resamples), paired two-sided sign-flip permutation tests (10,000 resamples), and Holm correction within configured analysis families. For paired differences $\delta_q=x_{q,b}-x_{q,a}$, Cohen's paired effect size is $d_z=\bar\delta/s_\delta$. Sign flipping assumes exchangeability under sign reversal. Missing or undefined values are excluded using available observations or complete pairs. Confidence intervals are not simultaneous intervals. Future-gain correlations are exploratory, not held-out predictions. A non-significant result is not proof of no effect.

</details>

## 6. Supplementary figures

<details>
<summary>Show additional figures</summary>

<!-- retrieval-figure: supplementary/01_semantic_similarity.png -->
![Semantic similarity](figures/supplementary/01_semantic_similarity.png)

*Within-round, cross-round and distinct-ID cosine similarity. DL and BRIGHT are displayed separately because their document embeddings use different models.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/02_retrieval_convergence.png -->
![Retrieval convergence](figures/supplementary/02_retrieval_convergence.png)

*Top-5 document overlap, historically unseen documents, and conditional semantic novelty. Semantic novelty excludes queries without new documents; valid sample sizes vary across rounds.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/03_gold_reachability.png -->
![Gold-document reachability](figures/supplementary/03_gold_reachability.png)

*Current and cumulative recall at retrieval depths 5, 10, 100 and 1000.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/04_gold_document_discovery.png -->
![Gold-document discovery](figures/supplementary/04_gold_document_discovery.png)

*Mean newly discovered relevant documents across expansion rounds. DL uses relevance grades >= 2 for gold-document identification; BRIGHT uses binary relevance.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/05_context_redundancy.png -->
![Feedback filtering and redundancy](figures/supplementary/05_context_redundancy.png)

*Historical feedback repetition, rejection rates, inspection depth, new feedback passage slots, blacklist size and within-context duplicate rates. The duplicate-rate panel is available for BRIGHT only.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/06_query_expansion.png -->
![Lexical novelty and query accumulation](figures/supplementary/06_query_expansion.png)

*Lexical novelty, new and repeated expansion terms, accumulated query length, vocabulary size and BM25 query Jaccard similarity. Word counts use lexical tokenisation rather than the Lucene analyser.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/07_retrieval_performance.png -->
![Official retrieval effectiveness](figures/supplementary/07_retrieval_performance.png)

*Official trec_eval nDCG@5 and nDCG@10 across retrieval rounds.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_ndcg_gain.png -->
![Convergence and future nDCG gain](figures/supplementary/08_future_ndcg_gain.png)

*Spearman associations between current-round features and next-round nDCG gains.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_new_gold_at_5.png -->
![Convergence and future gold discovery at 5](figures/supplementary/08_future_new_gold_at_5.png)

*Spearman associations with newly discovered relevant documents at retrieval depth 5.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_new_gold_at_1000.png -->
![Convergence and future gold discovery at 1000](figures/supplementary/08_future_new_gold_at_1000.png)

*Spearman associations with newly discovered relevant documents at retrieval depth 1000. Across the respective statistical testing families, none of the 196 valid correlations remained significant after Holm correction. Undefined correlations are omitted.*
<!-- /retrieval-figure -->

</details>

## 7. Validation and reproducibility

291/291 filtering reconstructions match ordered accepted texts, inspected counts, blacklist rejection counts and new blacklist additions (129 DL19, 162 DL20). This is not full prompt equivalence. There are 582 parsed expansions. Official Java trec_eval validation matches all eight original dataset-round nDCG@10 aggregates; 388 per-query round observations. The previous exponential-gain calculation is superseded. The final analysis contains 490 CI records, 444 paired comparisons, 417 valid tests, 217 Holm-significant tests, 194 future-gain observations and 130 valid correlations (zero Holm-significant).

Analysis root: `/scratch-shared/scur0915/retrieval_analysis`.

| Output | Relative path |
|---|---|
| Official evaluation | `official_ndcg/20261209_145424_242294` |
| Statistical analysis | `statistical_analysis/20261209_145819_902051` |
| Future gains | `convergence_future_gains/20261209_145838_213060` |

Use `08_statistical_analysis.py` and `09_convergence_future_gains.py` for final DL results. They consume the official per-query scores generated by the 07b evaluation step. The raw rankings are backed up under `~/thinkqe_backup/raw_runs`. Consult each output's config.json for exact source paths and parameters. Principal files: confidence_intervals.csv, paired_statistical_tests.csv, spearman_correlations.csv, performance_validation.csv. Absolute paths are environment-specific.

## 8. Limitations and future work

The results describe a single Qwen3.6 API seed; generation is not guaranteed deterministic, and the small TREC query sets limit statistical power. Semantic similarity depends on the embedding representation and does not directly measure relevance or factual diversity. Gold discovery is limited to available judgments. Longer vocabulary histories also affect lexical novelty.

Standard-run trajectories are observational. The accumulation ablation changes one configuration setting but independently generates expansions; it does not isolate a fixed-expansion mechanism or establish equivalence when a difference is nonsignificant. Query-level savings and latency are not established by query-length changes alone.
