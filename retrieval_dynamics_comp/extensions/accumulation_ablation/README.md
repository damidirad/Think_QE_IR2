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
| Dataset | TREC DL19 |
| Model | Qwen3.6 |
| Seed | 0 |
| Queries | 43 |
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
| DL20 | 54 | In progress |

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

Shaded regions represent pointwise 95% query-bootstrap
confidence intervals based on 10,000 resamples.
Asterisks indicate significant between-condition differences
after Holm correction within the corresponding metric family.

### Statistical and descriptive comparisons

| Metric | Round | Standard | No accumulation | Difference | Holm p |
|---|---|---:|---:|---:|---:|
| nDCG@10 (%) | R3 | 67.36 | 67.34 | -0.02 | 1.0000 |
| Overlap@5 (%) | R2 | 90.70 | 80.47 | -10.23 | **0.0175** |
| Overlap@5 (%) | R3 | 94.42 | 82.33 | -12.09 | **0.0056** |
| Cross-round similarity | R3 | 0.7072 | 0.6871 | -0.0201 | **0.0490** |
| Distinct-ID similarity | R3 | 0.6395 | 0.6257 | -0.0138 | 0.7647 |
| Cumulative Recall@5 (%) | R3 | 20.05 | 21.77 | +1.72 | 0.1432 |
| BM25 query words | R3 | 1954.26 | 660.56 | -1293.70 | — |

Differences are calculated as non-accumulation minus standard.
Differences between percentage-valued metrics are expressed
in percentage points. Query length is reported descriptively.

### Interpretation

The non-accumulating variant exhibits significantly lower
consecutive ranking overlap at R2 and R3.

Final-round cross-round semantic similarity also decreases,
although similarity excluding identical document IDs does
not differ significantly.

The final expanded query is 66.2% shorter, while no
statistically significant difference in nDCG@10 is detected.

These exploratory findings suggest that historical expansion
accumulation contributes to retrieval convergence.

## Statistical methodology

- Paired randomisation tests with 10,000 sign-flip resamples.
- Paired query-bootstrap confidence intervals with 10,000 resamples.
- Pointwise bootstrap confidence intervals for visualisation.
- Holm correction within separate metric families.
- Significance threshold: adjusted p < 0.05.

| Testing family | Comparisons | Significant after Holm correction |
|---|---:|---:|
| Retrieval effectiveness | 3 | 0 |
| Retrieval dynamics | 8 | 2 |
| Semantic similarity | 10 | 1 |

The effectiveness family includes R1-R3 comparisons.
The retrieval and semantic families focus on R2-R3,
where accumulation can affect the retrieval query.

Holm correction is applied separately within each family,
not jointly across all 21 comparisons. These analyses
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

| Validation | Result |
|---|---|
| Query coverage | 43/43 |
| Round coverage | 4/4 |
| API generations | 258/258 |
| Normal API termination | 258/258 |
| Empty responses or expansions | 0 |
| Thinking delimiter detection | 258/258 |
| Exact expansion extraction | 258/258 |
| Exact BM25 query reconstruction | 129/129 |
| Baseline per-query nDCG agreement | 43/43 |
| Gold-document count agreement | 43/43 |
| Embedding extraction validation | 100/100 exact matches |
| Retrieved-document embedding coverage | 100% |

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

Extraction was performed on Snellius. Subsequent analysis
was performed locally using the original semantic
similarity pipeline.

## Result files

All processed experimental results are retained to support
transparency, reproducibility and independent verification.

| File | Description |
|---|---|
| [Effectiveness statistics](results/dl19/effectiveness_statistics.csv) | Paired nDCG@10 comparisons, confidence intervals and adjusted p-values. |
| [Retrieval statistics](results/dl19/retrieval_statistics.csv) | Statistical comparisons of ranking overlap, document discovery and cumulative recall. |
| [Semantic statistics](results/dl19/semantic_statistics.csv) | Statistical comparisons of semantic similarity and novelty, including paired sample sizes. |
| [Standard per-query results](results/dl19/standard_Qwen3.6_s0_per_query.csv) | Individual-query retrieval dynamics for standard ThinkQE. |
| [Standard summary](results/dl19/standard_Qwen3.6_s0_summary.csv) | Round-level mean retrieval dynamics for standard ThinkQE. |
| [Non-accumulation per-query results](results/dl19/noaccum_Qwen3.6_s0_per_query.csv) | Individual-query retrieval dynamics without accumulation. |
| [Non-accumulation summary](results/dl19/noaccum_Qwen3.6_s0_summary.csv) | Round-level mean retrieval dynamics without accumulation. |

The per-query files contain 172 observations for DL19
(43 queries across four retrieval rounds).

Figures:

- [DL19 comparative figure (PNG)](figures/dl19_accumulation_ablation.png)
- [DL19 comparative figure (PDF)](figures/dl19_accumulation_ablation.pdf)

## Limitations

This is an exploratory single-seed ablation with independently
generated expansions in the two conditions. Differences
may therefore also reflect generation variability.

The absence of a significant effectiveness difference does
not establish statistical equivalence or non-inferiority.

The semantic similarity result is borderline significant
and depends on the specified multiple-testing family.
An independent semantic effect beyond repeated document
identities is not established.

Increased semantic novelty is not established.

Shorter queries suggest potential efficiency benefits,
but retrieval latency has not been measured.

Further evaluation across datasets and seeds is required
to assess the robustness of these findings.
