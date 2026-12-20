# ThinkQE retrieval dynamics: BRIGHT

This README supports Section 6 (Retrieval Dynamics) of the report for the seven BRIGHT domains (Qwen3.6 API, seed 0).

**Start here:** [Main findings](#2-main-findings) and [domain-level retrieval dynamics](#domain-level-retrieval-dynamics) correspond to the report. The [detailed results](#4-detailed-results), [metric definitions](#5-mathematical-definitions-and-statistical-methodology) and [supplementary figures](#6-supplementary-figures) provide further evidence. See [TREC DL19/DL20](../retrieval_dynamics_comp/README.md) and [query difficulty](../query_difficulty_analysis/README.md).

| Domain | Queries | Gold judgments |
|---|---:|---:|
| biology | 103 | 391 |
| earth_science | 116 | 588 |
| economics | 103 | 800 |
| psychology | 101 | 692 |
| robotics | 101 | 521 |
| stackoverflow | 117 | 569 |
| sustainable_living | 108 | 576 |
| Total | 749 | 4137 |

R0 plus three expansion rounds, K=5, m=2, temperature 0.7, repeat weight 3, filtering and accumulation enabled, retrieval depth 1000. Binary gold relevance ≥1. Feedback truncation setting max_demo_len=512. Embeddings: reason-embed-qwen3-4b-0928, 2560 dimensions, 11,960 matched domain-scoped document keys, all normalised. These embeddings differ from DL SBERT; absolute similarity scores should not be compared directly across benchmarks.

## 1. Research overview and pipeline

We compare raw BM25 rankings, feedback passages and expansion vocabulary across rounds, and examine whether convergence predicts later retrieval gains.

R0 uses the original query. Each subsequent round selects five feedback passages, generates two expansions, accumulates them and runs BM25 again. Filtering changes feedback selection, not BM25 retrieval eligibility.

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

The table uses the report’s top-five metrics. All means are domain-macro averages; nDCG@10 and proportions marked as percentages use the 0–100 scale.

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| nDCG@10 (×100) | 17.20 | 36.96 | 37.80 | 37.82 |
| Overlap@5 (%) | — | 38.3 | 86.6 | 91.6 |
| Distinct-ID similarity@5 | — | .793 | .848 | .850 |
| New docs@5 | 5.00 | 3.09 | .54 | .28 |
| New gold@5 | .48 | .69 | .08 | .04 |
| Cumulative Recall@5 (%) | 14.3 | 33.5 | 35.3 | 36.0 |
| Lexical novelty (%) | — | 87.5 | 44.0 | 30.7 |
| Query words | — | 1509 | 3143 | 4752 |
| Historical feedback repetition (%) | — | — | 0.0 | 44.0 |

Top-five overlap and distinct-ID similarity increase while new document discovery and lexical novelty decline. About 85% of additional gold passages at depth five are found in R1, and 95.8% of net macro nDCG@10 improvement occurs in the same round. Queries grow approximately threefold. Conditional semantic novelty does not decrease monotonically.

All seven domains show significant R1–R3 increases in overlap and decreases in lexical novelty and new gold@5 discovery (21/28 comparisons, adjusted p = .0028 for each significant result). No individual domain has a significant R1–R3 nDCG@10 improvement after correction. See the [domain-level results](#domain-level-retrieval-dynamics).

None of the 66 valid BRIGHT future-gain correlations, nor any of its eight nonlinear group tests, survives Holm correction. The results do not establish that these features reliably predict effectiveness gains. The [difficulty and stopping analysis](../query_difficulty_analysis/README.md) examines potential expansion-round savings instead.

New gold@5 counts previously unseen judged-relevant passages at depth five. Additional cutoffs are reported under [gold-document reachability](#gold-document-reachability-04). Accumulation ablation was performed on DL19 and DL20 only, due to computational constraints.

<a id="3-main-figure"></a>

## 3. Additional overview figure

<details>
<summary>Show the combined retrieval dynamics figure</summary>

<!-- retrieval-figure: publication/retrieval_dynamics_combined.png -->
![Overview of retrieval dynamics](../retrieval_dynamics_comp/figures/main/retrieval_dynamics_combined.png)

*Additional visual overview of comparative retrieval dynamics for DL19, DL20 and BRIGHT using Qwen3.6, seed 0. Error bars represent pointwise 95% bootstrap confidence intervals.*
<!-- /retrieval-figure -->

</details>

## 4. Detailed results

Supporting results for the report. The domain-level comparison is also reported in Section 6; the remaining tables include additional metrics, deeper cutoffs and diagnostics.

### Official retrieval effectiveness (08)

<details>
<summary>Show results and details</summary>

| Metric | R0 | R1 | R2 | R3 |
|---|---|---|---|---|
| nDCG@10 | .1720 [.1525,.1916] | .3696 [.3450,.3940] | .3780 [.3540,.4025] | .3782 [.3539,.4031] |
| Overlap @5 | - | .3826 [.3634,.4018] | .8663 [.8554,.8770] | .9157 [.9067,.9245] |
| Overlap @10 | - | .4159 [.3987,.4331] | .8803 [.8721,.8881] | .9311 [.9245,.9372] |
| Lexical novelty | - | .8751 [.8712,.8789] | .4398 [.4353,.4444] | .3069 [.3028,.3112] |

Most net macro nDCG improvement occurs in the first expansion; later rounds can still help or harm individual queries.

</details>

### Per-query retrieval effectiveness distributions

<details>
<summary>Show results and details</summary>

While aggregate nDCG@10 captures overall retrieval effectiveness, it can hide substantial variability across individual queries. A complementary analysis examines these distributions across BRIGHT domains and retrieval rounds using the local Qwen3.6-27B-FP8 experiments.

See [per-query retrieval effectiveness](query_score_distributions/README.md) for violin plots, descriptive statistics, validation and interpretation.

</details>

### Future-gain associations (09)

<details>
<summary>Show results and details</summary>

| Outcome | R1→R2 | R2→R3 |
|---|---:|---:|
| Mean next nDCG gain | .0084 | .0002 |
| Positive gain rate | .2247 | .1423 |
| Negative gain rate | .1507 | .1338 |
| Unchanged rate | .6246 | .7238 |
| Next new gold @5 | .0802 | .0396 |
| Next new gold @1000 | .0631 | .0165 |

| Current round | Feature | Next outcome | Macro rho | Holm p |
|---|---|---|---:|---:|
| R1 | Distinct-ID cross similarity | nDCG gain | -.1102 | .1848 |
| R1 | All-pairs cross similarity | nDCG gain | -.1079 | .2015 |
| R1 | Overlap | nDCG gain | -.0748 | 1.0000 |
| R1 | Conditional semantic novelty | nDCG gain | .0835 | 1.0000 |
| R2 | Distinct-ID cross similarity | nDCG gain | -.0382 | 1.0000 |
| R2 | Conditional semantic novelty | nDCG gain | .0750 | 1.0000 |

84 correlation records, 66 valid, zero Holm-significant. All valid absolute correlations are below .12. Constant or undefined features are not interpreted as zero correlations.

Overall, no valid correlation survives Holm correction. Aggregate convergence does not establish reliable query-level prediction.

</details>

### Domain-level retrieval dynamics

<details>
<summary>Show results and details</summary>

To examine whether aggregate convergence is consistent across BRIGHT domains,
we compare R1 and R3 separately within all seven domains using the same
Qwen3.6 API experiment (seed 0, 749 queries).

| Domain | Queries | Δ Overlap@5 (pp) | Δ Lexical novelty (pp) | Δ New gold@5 | Δ nDCG@10 (points) | Holm p (nDCG) |
|---|---:|---:|---:|---:|---:|---:|
| Biology | 103 | +55.73 | -59.52 | -1.18 | +0.54 | 1.0000 |
| Earth Science | 116 | +57.24 | -59.12 | -0.97 | +0.15 | 1.0000 |
| Economics | 103 | +51.07 | -57.78 | -0.47 | +0.24 | 1.0000 |
| Psychology | 101 | +57.82 | -55.45 | -0.60 | +0.35 | 1.0000 |
| Robotics | 101 | +46.93 | -53.21 | -0.42 | +2.47 | 0.0812 |
| Stack Overflow | 117 | +52.14 | -53.18 | -0.48 | +1.25 | 0.7511 |
| Sustainable Living | 108 | +52.22 | -59.49 | -0.41 | +1.04 | 0.7511 |

All differences are R3 minus R1. Overlap and lexical novelty are
expressed in percentage points, nDCG@10 on a 0-100 scale,
and new gold as passages per query.

#### Statistical validation

For each domain and metric, query-level R1 and R3 observations
are paired. We use two-sided paired sign-flip randomization tests
(10,000 resamples), pointwise 95% percentile bootstrap confidence
intervals (10,000 resamples), and Cohen's paired effect size dz.
Holm correction is applied jointly across all 28 comparisons.

| Metric | Significant domains | Total domains |
|---|---:|---:|
| Overlap@5 | 7 | 7 |
| Lexical novelty | 7 | 7 |
| New gold@5 | 7 | 7 |
| nDCG@10 | 0 | 7 |
| Total | 21 | 28 |

All 21 significant comparisons have Holm-adjusted p = 0.0028.

Overlap increases significantly in every domain, while lexical
novelty and new gold discovery decrease significantly. In contrast,
none of the seven domain-level nDCG@10 gains remains significant
after correction. Robotics exhibits the largest observed gain
(+2.47 points, raw p = 0.0116, Holm p = 0.0812).

Three domains achieve their highest mean nDCG@10 in R2.
These results support consistent retrieval convergence across domains,
despite variation in observed effectiveness gains.

The analysis does not establish equivalence between R1 and R3,
significant differences between domains, or predictive utility
of convergence features. Results are conditional on a single API seed.

#### Reproducibility

- [Descriptive analysis script](extensions/bright_per_domain/bright_per_domain.py)
- [Statistical analysis script](extensions/bright_per_domain/per_domain_statistics.py)
- [All domain-round results](extensions/bright_per_domain/per_domain_all_rounds.csv)
- [Domain summary](extensions/bright_per_domain/per_domain_summary.csv)
- [Paired statistical tests](extensions/bright_per_domain/per_domain_statistical_tests.csv)

Snellius directory:

`/scratch-shared/scur0915/retrieval_analysis_extensions/bright_per_domain`

The scripts reuse existing query-level outputs; no additional
retrieval or LLM generation is required.

</details>

### Additional convergence diagnostics

<details>
<summary>Show results and details</summary>

The original 66 valid BRIGHT future-gain correlations are
complemented by eight exploratory nonlinear group comparisons.
None remains significant after Holm correction.

See the [cross-dataset convergence diagnostics](../retrieval_dynamics_comp/README.md#nonlinear-convergence-diagnostics)
for the methodology, coverage limitations and results.

</details>

### Raw ranking similarity (03)

<details>
<summary>Show results and details</summary>

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| Within similarity @5 | .8073 | .8498 | .8516 | .8511 |
| Cross similarity @5 | - | .8057 | .8736 | .8773 |
| Distinct-ID cross similarity @5 | - | .7928 | .8479 | .8503 |
| Gold similarity @5 | .7611 | .8138 | .8152 | .8156 |
| Overlap @5 | - | .3826 | .8663 | .9157 |
| Jaccard @5 | - | .2753 | .7927 | .8653 |
| New documents @5 | 5 | 3.0870 | .5383 | .2782 |
| Conditional semantic novelty @5 | - | .1469 | .1095 | .1127 |
| Zero-filled semantic novelty @5 | 0 | .1427 | .0470 | .0276 |
| Within similarity @10 | .7888 | .8267 | .8281 | .8283 |
| Cross similarity @10 | - | .7864 | .8410 | .8435 |
| Distinct-ID cross similarity @10 | - | .7784 | .8258 | .8276 |
| Overlap @10 | - | .4159 | .8803 | .9311 |
| Conditional semantic novelty @10 | - | .1399 | .1025 | .0949 |
| Zero-filled semantic novelty @10 | 0 | .1389 | .0628 | .0272 |

Zero-filled novelty is a separate descriptive metric assigning zero when conditional novelty is undefined. It combines novelty availability and magnitude; it is not the conditional metric.

Across retrieval rounds, raw rankings become increasingly similar even when identical-ID comparisons are excluded. New IDs become rare; conditional novelty is not necessarily monotonic.

</details>

### Lexical novelty and accumulation (07)

<details>
<summary>Show results and details</summary>

| Metric | R1 | R2 | R3 |
|---|---:|---:|---:|
| Expansion words | 1152.6758 | 1228.7549 | 1199.7387 |
| Unique expansion terms | 408.6110 | 418.0499 | 413.7014 |
| New expansion terms | 360.4334 | 186.8329 | 129.3565 |
| Repeated expansion terms | 48.1777 | 231.2171 | 284.3449 |
| Lexical novelty | .8751 | .4398 | .3069 |
| Original-query Jaccard | .1136 | .1119 | .1127 |
| Previous-expansion Jaccard | - | .3783 | .3875 |
| BM25 query words | 1508.8967 | 3143.3796 | 4751.8976 |
| BM25 unique terms | 437.7149 | 624.5478 | 753.9044 |
| BM25 previous-round Jaccard | .1810 | .7031 | .8302 |
| Removed BM25 terms | 0 | 0 | 0 |

As expansions accumulate, query length increases while the proportion of new vocabulary decreases. Growing vocabulary history contributes to this pattern; it is not evidence of a causal filter effect.

</details>

### Gold-document reachability (04)

<details>
<summary>Show results and details</summary>

| Metric | R0 | R1 | R2 | R3 |
|---|---:|---:|---:|---:|
| New gold @5 | .4761 | .6855 | .0802 | .0396 |
| New gold @10 | .7389 | .8565 | .1106 | .0260 |
| New gold @100 | 1.8819 | 1.3055 | .0766 | .0426 |
| New gold @1000 | 3.5552 | .9999 | .0631 | .0165 |
| Cumulative recall @5 | .1434 | .3351 | .3526 | .3604 |
| Cumulative recall @10 | .2056 | .4285 | .4490 | .4539 |
| Cumulative recall @100 | .4295 | .6865 | .7017 | .7096 |
| Cumulative recall @1000 | .7080 | .8888 | .8987 | .9003 |
| Current gold @1000 | 3.5552 | 4.5022 | 4.5330 | 4.5250 |
| Current recall @1000 | .7080 | .8834 | .8858 | .8820 |

Most additional judged gold discovery occurs at R1. Results at depths 10–1000 supplement the report’s top-five analysis. Cumulative recall measures historical coverage, not the quality of a single ranking.

</details>

### Feedback filtering and redundancy (05-06)

<details>
<summary>Show results and details</summary>

| Metric | R1 | R2 | R3 |
|---|---:|---:|---:|
| Inspected candidates | 5 | 7.3247 | 10.3019 |
| Rejected candidates | 0 | 2.3247 | 5.3019 |
| Rejection rate | 0 | .2789 | .5110 |
| Blacklist size (texts) | 0 | 2.2731 | 5.1956 |
| Repeated previous-context slots | - | 0 | 1.7386 |
| Repeated historical-context slots | - | 0 | 2.1991 |
| New context slots | 5 | 5 | 2.8009 |
| Historical repetition rate (text) | - | 0 | .4398 |
| Historical repetition rate (ID) | - | 0 | .4361 |
| Unique context texts | 4.8645 | 4.8604 | 4.8765 |
| Within-context duplicate slots | .1355 | .1396 | .1235 |
| Context has duplicate texts (rate) | .1134 | .1042 | .0960 |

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

For BRIGHT, let $\mathcal D_t^x$ be the domains with defined means and $\bar{x}_{g,t}$ the query mean within domain $g$.

$`\bar{x}_{macro,t}=\frac{1}{|\mathcal D_t^x|}\sum_{g\in\mathcal D_t^x}\bar{x}_{g,t}`$

Each eligible domain receives equal weight; pooled means instead weight each valid query equally. Tables below report macro means unless stated otherwise.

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

### Official retrieval effectiveness (08)

$$DCG@k=\sum_{i=1}^{k}\frac{rel_i}{\log_2(i+1)},\qquad nDCG@k=DCG@k/IDCG@k$$

Here i is rank, rel is the judged grade (unjudged treated as zero), and IDCG is the ideal DCG. Use official trec_eval conventions, including its zero-ideal handling and ranking/tie behaviour. Binary gold thresholds are separate from graded nDCG.

$$\Delta_t=nDCG@10(t+1)-nDCG@10(t)$$

Future outcomes also include next-round newly discovered gold counts at k=5 and 1000. Features from R1 and R2 are paired only with their next-round outcomes. Spearman correlation is Pearson correlation of average ranks, undefined for constant variables or insufficient valid observations. Fourteen features cover semantic similarity, overlap, new documents, feedback redundancy and lexical/accumulation measures.

### Statistical methodology and future gains (08-09)

Use query-level observations, pointwise 95% percentile bootstrap intervals (10,000 resamples), paired two-sided sign-flip permutation tests (10,000 resamples), and Holm correction within configured analysis families. For paired differences $\delta_q=x_{q,b}-x_{q,a}$, Cohen's paired effect size is $d_z=\bar\delta/s_\delta$. Sign flipping assumes exchangeability under sign reversal. Missing or undefined values are excluded using available observations or complete pairs. Confidence intervals are not simultaneous intervals. Future-gain correlations are exploratory, not held-out predictions. A non-significant result is not proof of no effect.


#### BRIGHT aggregation


Primary results are equal-domain macro averages: for metric x, average valid queries within each domain, then average the valid domain means with equal weights. Pooled query averages are secondary. Bootstrap resamples queries within domains; paired tests preserve domain weights. Pooled standard deviations and Cohen's dz are not macro effect sizes. Correlations are calculated within each eligible domain (at least five valid queries, nonconstant variables), then averaged equally across eligible domains. Permutations shuffle outcomes within domains; Holm correction covers all valid macro correlations. Bootstrap replicates require all included domains to be defined.

</details>

## 6. Supplementary figures

<details>
<summary>Show additional figures</summary>

<!-- retrieval-figure: supplementary/01_semantic_similarity.png -->
![Semantic similarity](../retrieval_dynamics_comp/figures/supplementary/01_semantic_similarity.png)

*Within-round, cross-round and distinct-ID cosine similarity. DL and BRIGHT are displayed separately because their document embeddings use different models.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/02_retrieval_convergence.png -->
![Retrieval convergence](../retrieval_dynamics_comp/figures/supplementary/02_retrieval_convergence.png)

*Top-5 document overlap, historically unseen documents, and conditional semantic novelty. Semantic novelty excludes queries without new documents; valid sample sizes vary across rounds.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/03_gold_reachability.png -->
![Gold-document reachability](../retrieval_dynamics_comp/figures/supplementary/03_gold_reachability.png)

*Current and cumulative recall at retrieval depths 5, 10, 100 and 1000.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/04_gold_document_discovery.png -->
![Gold-document discovery](../retrieval_dynamics_comp/figures/supplementary/04_gold_document_discovery.png)

*Mean newly discovered relevant documents across expansion rounds. DL uses relevance grades >= 2 for gold-document identification; BRIGHT uses binary relevance.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/05_context_redundancy.png -->
![Feedback filtering and redundancy](../retrieval_dynamics_comp/figures/supplementary/05_context_redundancy.png)

*Historical feedback repetition, rejection rates, inspection depth, new feedback passage slots, blacklist size and within-context duplicate rates. The duplicate-rate panel is available for BRIGHT only.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/06_query_expansion.png -->
![Lexical novelty and query accumulation](../retrieval_dynamics_comp/figures/supplementary/06_query_expansion.png)

*Lexical novelty, new and repeated expansion terms, accumulated query length, vocabulary size and BM25 query Jaccard similarity. Word counts use lexical tokenisation rather than the Lucene analyser.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/07_retrieval_performance.png -->
![Official retrieval effectiveness](../retrieval_dynamics_comp/figures/supplementary/07_retrieval_performance.png)

*Official trec_eval nDCG@5 and nDCG@10 across retrieval rounds.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_ndcg_gain.png -->
![Convergence and future nDCG gain](../retrieval_dynamics_comp/figures/supplementary/08_future_ndcg_gain.png)

*Spearman associations between current-round features and next-round nDCG gains.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_new_gold_at_5.png -->
![Convergence and future gold discovery at 5](../retrieval_dynamics_comp/figures/supplementary/08_future_new_gold_at_5.png)

*Spearman associations with newly discovered relevant documents at retrieval depth 5.*
<!-- /retrieval-figure -->

<!-- retrieval-figure: supplementary/08_future_new_gold_at_1000.png -->
![Convergence and future gold discovery at 1000](../retrieval_dynamics_comp/figures/supplementary/08_future_new_gold_at_1000.png)

*Spearman associations with newly discovered relevant documents at retrieval depth 1000. Across the respective statistical testing families, none of the 196 valid correlations remained significant after Holm correction. Undefined correlations are omitted.*
<!-- /retrieval-figure -->

</details>

## 7. Validation and reproducibility

- 749 queries, 2,996 retrieval query-rounds, 2,247 feedback events, 4,494 individual expansions.
- All 112 initial metric checks and 28 official nDCG validation checks passed. Official Java trec_eval replaces the earlier manual calculation; score ties were a possible contributor to the discrepancy.
- Text-based filter reconstruction matches 2,247/2,247 events; ID-only reconstruction matches 2,144/2,247. 240 feedback lists contain duplicate texts. Exact text comparison is therefore essential. Reconstructed corpus byte-equivalence to the original run was not established.
- Candidate text extraction: 224,700 occurrences, 50,512 unique domain-ID keys, 47,460 unique domain-text keys; no missing required texts. Embedding extraction matched all 11,960 required keys.
- 616 CI records, 560 paired comparisons, 516 valid tests, 173 significant macro and 173 significant pooled tests (not independent findings). 1,498 future-gain observations, 66 valid correlations.

Root: `/scratch-shared/scur0915/retrieval_analysis_bright/bright_Qwen3.6_standard_k5_s0_r0-1-2-3`.

| Output | Relative path |
|---|---|
| Semantic similarity | `semantic_similarity_rel1_k5`, `semantic_similarity_rel1_k10` |
| Gold reachability | `gold_reachability_rel1_k5-10-100-1000` |
| Candidate text | `passage_texts/candidate_passage_texts.parquet` |
| Filtering validation | `filtering_reconstruction_validation` |
| Feedback redundancy | `document_redundancy_trajectory_context5_filter-enabled` |
| Expansion analysis | `query_expansion_analysis/Qwen3.6_s0_20261208_183934_979387` |
| Statistics | `statistical_analysis/20261208_184829_475732` |
| Future gains | `convergence_future_gains/20261209_143716_384821` |

Raw runs: `/scratch-shared/scur0920/thinkqe/outputs`. Corpus: xlangai/BRIGHT documents revision `8c3fa985016abc6b0e914d82dd01950e0669c0b7`. Embedding index: castorini/prebuilt-indexes-bright, revision `3d6370ba43a5f5b805eb8f544e1cf43ce472d702`. Filter source audit commit `c0c5df7694bc436d95e645708d13bdb18594ad6c`; original run was dirty. The BRIGHT 09 script imports feature lists and Holm implementation from sibling DL 09 script. Preserve that dependency. Consult output config.json for exact source paths, and retain full CSVs for domain-specific results and intervals.

## 8. Limitations and future work

Results describe one Qwen3.6 API seed, with filtering and accumulation enabled. Domain differences and embedding choice affect interpretation; similarity does not directly measure factual diversity or relevance. Gold discovery is limited to available judgments, and lexical novelty depends on the growing vocabulary history.

The standard-run analysis does not isolate causal effects of filtering or accumulation. A BRIGHT accumulation ablation remains future work due to computational constraints. Neither aggregate convergence nor nonsignificant future-gain associations establish query-level effectiveness saturation.
