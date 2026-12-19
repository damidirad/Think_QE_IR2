# Historical Expansion Accumulation Ablation

## Research objective

This extension investigates whether retaining historical query
expansions contributes to retrieval convergence in ThinkQE.

We compare standard ThinkQE with a non-accumulating variant
to examine the relationship between expansion accumulation,
ranking stability, semantic similarity, relevant-document
discovery, query length and retrieval effectiveness.

## Experimental configuration

| Parameter | Value |
|---|---|
| Datasets | TREC DL19 and DL20 |
| Model | Qwen3.6 |
| Seed | 0 |
| Queries | 43 (DL19), 54 (DL20) |
| Expansion rounds | 3 |
| Generations per query per round | 2 |
| Feedback passages | 5 |
| Temperature | 0.7 |
| Query repetition weight | 3 |
| Redundancy filtering | Enabled in both conditions |
| Accumulation | Enabled vs. disabled |
| Gold-document relevance threshold | >= 2 |

### Experimental status

| Dataset | Queries | Status |
|---|---:|---|
| DL19 | 43 | Completed and validated |
| DL20 | 54 | Completed and validated |

## Implementation

Standard ThinkQE constructs the retrieval query using the
original query and accumulated expansions from current and
previous interaction rounds.

The non-accumulating variant retains only the expansions
generated in the current round.

Both conditions retain redundancy filtering and the same
query repetition rule, generation budget and retrieval
configuration. The number of original-query repetitions
can nevertheless change because it depends on expansion length.

Accumulation does not affect the first expansion round,
as no historical expansions are available at that point.

## Main results

### DL19 retrieval and semantic dynamics

![DL19 accumulation ablation](figures/dl19_accumulation_ablation.png)

### DL20 retrieval and semantic dynamics

![DL20 accumulation ablation](figures/dl20_accumulation_ablation.png)

Shaded regions represent pointwise 95% query-bootstrap
confidence intervals based on 10,000 resamples.
Asterisks indicate significant between-condition differences
after Holm correction within the corresponding metric family.

### Comparative results

| Metric | DL19 R2 | DL19 R3 | DL20 R2 | DL20 R3 |
|---|---:|---:|---:|---:|
| Overlap@5 (pp) | -10.23* | -12.09* | -12.22* | -7.78* |
| New documents@5 | +0.44 | +0.28 | +0.50* | +0.19 |
| New gold documents@5 | +0.21 | +0.19 | +0.09 | +0.04 |
| Cumulative Recall@5 (pp) | +1.48 | +1.72 | +0.98 | +1.32 |
| Cross-round similarity | -0.0103 | -0.0201* | -0.0184 | -0.0119 |
| Distinct-ID similarity | -0.0019 | -0.0138 | -0.0119 | -0.0081 |
| nDCG@10 (pp) | +0.65 | -0.02 | -1.45 | -2.12* |
| Query length change (%) | -50.48 | -66.20 | -46.64 | -68.02 |

Differences are calculated as non-accumulation minus standard.
Percentage-point differences are denoted by pp.
Asterisks indicate Holm-adjusted p < 0.05 within the
corresponding dataset and metric family.
Query length changes are descriptive.

### Interpretation

Disabling historical expansion accumulation significantly
reduces consecutive ranking overlap at R2 and R3 on both
DL19 and DL20.

On DL20, the number of previously unseen documents at R2
also increases significantly (adjusted p = 0.0021).
Increases in relevant-document discovery and cumulative
Recall@5 do not survive Holm correction.

Cross-round semantic similarity decreases in both datasets
at R2 and R3, but only the DL19 R3 comparison remains
significant after correction (adjusted p = 0.0490).
Distinct-ID similarity does not differ significantly.

Final query length decreases by 66.20% on DL19 and
68.02% on DL20.

No significant effectiveness difference is detected on DL19.
On DL20, final-round nDCG@10 decreases by 2.12 percentage
points (adjusted p = 0.0435).

These exploratory findings suggest a potential trade-off
between ranking exploration and retrieval effectiveness.

## Statistical methodology

- Paired randomisation tests with 10,000 sign-flip resamples.
- Paired query-bootstrap confidence intervals with 10,000 resamples.
- Pointwise bootstrap confidence intervals for visualisation.
- Holm correction within separate metric families.
- Significance threshold: adjusted p < 0.05.

| Testing family | Tests per dataset | DL19 significant | DL20 significant |
|---|---:|---:|---:|
| Retrieval effectiveness | 3 | 0 | 1 |
| Retrieval dynamics | 8 | 2 | 3 |
| Semantic similarity | 10 | 1 | 0 |
| Total | 21 | 3 | 4 |

The effectiveness family includes R1-R3 comparisons.
The retrieval and semantic families focus on R2-R3,
where accumulation can affect the retrieval query.

Holm correction is applied separately within each dataset
and metric family, not jointly across all 42 comparisons. These analyses
are exploratory.

Semantic novelty comparisons use only queries with valid
observations in both conditions. Paired sample sizes are
reported in the corresponding statistics file.

## Analysis pipeline

The extension reuses the original retrieval dynamics
and semantic similarity pipelines.

| Script | Purpose |
|---|---|
| `00_validate_implementation.py` | Validate non-accumulation configuration and reconstruct BM25 queries. |
| `01_prepare_data.py` | Prepare standard-condition retrieval dynamics from existing analysis outputs. |
| `02_retrieval_comparison.py` | Extract retrieval and lexical dynamics from experimental trajectories. |
| `03_statistical_analysis.py` | Compare per-query retrieval effectiveness. |
| `04_retrieval_statistics.py` | Perform paired retrieval dynamics comparisons. |
| `05_extract_embeddings_selective.py` | Extract missing document embeddings from the original FAISS index. |
| `06_semantic_statistics.py` | Perform paired semantic similarity comparisons. |
| `07_generate_figures.py` | Generate comparative figures with bootstrap confidence intervals. |

Per-query effectiveness is evaluated using the official
TREC evaluation pipeline through `evaluate_noaccum.py`
in the parent retrieval dynamics directory.

Document collection and semantic similarity calculations
reuse the original scripts:

- `01_collect_documents.py`
- `03_semantic_similarity.py`

The original full-index embedding extraction is replaced
by validated selective extraction when memory is limited.

### Dependencies and data

Analysis dependencies are documented in the repository-level
`requirements.txt`.

Figure generation was tested with NumPy 1.24.1,
Pandas 1.5.3 and Matplotlib 3.6.3.

Raw API outputs, retrieval runs and embedding archives
are maintained separately from the processed result files.

Full end-to-end reproduction requires access to these
experimental artifacts and the original embedding resources.

## Implementation and data validation

| Validation | DL19 | DL20 |
|---|---|---|
| Query coverage | 43/43 | 54/54 |
| Round coverage | 4/4 | 4/4 |
| Expected API generations | 258 | 324 |
| Normal API termination | 258/258 | Not yet audited |
| Empty responses or expansions | 0 | Not yet audited |
| Thinking delimiter detection | 258/258 | Not yet audited |
| Exact expansion extraction | 258/258 | Not yet audited |
| Exact BM25 query reconstruction | 129/129 | 162/162 |
| Baseline per-query nDCG agreement | 43/43 | 54/54 |
| Gold-document count agreement | 43/43 | Not separately audited |
| Embedding extraction validation | 100/100 | 100/100 |
| Retrieved-document embedding coverage | 100% | 100% |

Query length is measured using the same regex-based
tokenisation as the original retrieval analysis.

### Memory-efficient embedding extraction

Document embeddings are obtained from the original SBERT
FAISS IndexFlatIP index through selective binary reads.

The extraction procedure was validated against 100 randomly
sampled previously extracted embeddings, yielding exact
numerical agreement for all sampled vectors.

For DL19 non-accumulation, 369 of 375 unique retrieved
documents already had embeddings in the ground-truth
archive. The remaining six vectors were extracted from
the original index, resulting in 100% embedding coverage.

For DL20, 462 of 480 unique retrieved documents already
had embeddings. The remaining 18 vectors were extracted,
also resulting in 100% embedding coverage.

Extraction was performed on Snellius. Subsequent analysis
was performed locally using the original semantic
similarity pipeline.

## Result files

| Description | DL19 | DL20 |
|---|---|---|
| Effectiveness statistics | [CSV](results/dl19/effectiveness_statistics.csv) | [CSV](results/dl20/effectiveness_statistics.csv) |
| Retrieval statistics | [CSV](results/dl19/retrieval_statistics.csv) | [CSV](results/dl20/retrieval_statistics.csv) |
| Semantic statistics | [CSV](results/dl19/semantic_statistics.csv) | [CSV](results/dl20/semantic_statistics.csv) |
| Standard per-query results | [CSV](results/dl19/standard_Qwen3.6_s0_per_query.csv) | [CSV](results/dl20/standard_Qwen3.6_s0_per_query.csv) |
| Standard summary | [CSV](results/dl19/standard_Qwen3.6_s0_summary.csv) | [CSV](results/dl20/standard_Qwen3.6_s0_summary.csv) |
| Non-accumulation per-query results | [CSV](results/dl19/noaccum_Qwen3.6_s0_per_query.csv) | [CSV](results/dl20/noaccum_Qwen3.6_s0_per_query.csv) |
| Non-accumulation summary | [CSV](results/dl19/noaccum_Qwen3.6_s0_summary.csv) | [CSV](results/dl20/noaccum_Qwen3.6_s0_summary.csv) |

Per-query retrieval dynamics files contain 172 observations
for DL19 and 216 for DL20.

### Figures

- [DL19 PNG](figures/dl19_accumulation_ablation.png)
- [DL19 PDF](figures/dl19_accumulation_ablation.pdf)
- [DL20 PNG](figures/dl20_accumulation_ablation.png)
- [DL20 PDF](figures/dl20_accumulation_ablation.pdf)

## Limitations

This is an exploratory single-seed ablation with independently
generated expansions in the two conditions. Differences
may therefore also reflect generation variability.

The absence of a significant effectiveness difference does
not establish statistical equivalence or non-inferiority.

The DL19 R3 semantic similarity result is borderline significant
and depends on the specified multiple-testing family.
An independent semantic effect beyond repeated document
identities is not established.

Increased semantic novelty is not established.

Shorter queries suggest potential efficiency benefits,
but retrieval latency has not been measured.

Further evaluation across datasets and seeds is required
to assess the robustness of these findings.

The corresponding retrieval-dynamics ablation on BRIGHT
is left for future work due to computational constraints.
