# ThinkQE experiment results

The initial Snellius inventory was checked on **2026-12-03**. The report was refreshed on **2026-12-10** against the current branch heads and the new analysis artifacts. The tables cover retrieval, answer generation, coverage, adaptive stopping, and the query- and document-level analyses. The scratch appendices retain individual seeds, intermediate rounds, pilot conditions, and source filenames. Scores reproduced from saved rankings are identified separately from scores read from experiment outputs or retained in the draft.

## What the results support

- **Query expansion improves retrieval.** Qwen3.6 API runs move TREC DL19 and DL20 nDCG@10 from 50.6 / 48.0 to 67.4 / 67.7. On the seven BRIGHT StackExchange domains, the same runs rise from 17.2 to 37.8. Round 1 already reaches 37.0 on BRIGHT. The difficulty analysis finds that high-baseline queries lose nDCG@10 on average in rounds 2 and 3.
- **Ranking convergence reduced expansion work in the local AdaThinkQE runs.** It averaged 38.55 nDCG@10 across seven domains at seed 0 and stopped 505 of 749 queries before the cap. It used 1,718 rounds, 23.54% fewer than the fixed three-round budget. The AdaThinkQE section reports query-level standard deviations.
- **The first expansion delivers most of the retrieval gain.** In the Qwen3.6 API analysis, round 1 accounts for 91.4% of net DL19 nDCG@10 gain, 95.7% on DL20, and 95.8% on BRIGHT. DL20 also gains 1.14 points from round 2 to round 3 (Holm-adjusted p = 0.0384). Across the three datasets, none of 196 valid exploratory correlations between convergence signals and next-round gains survives Holm correction.
- **The local BRIGHT gains vary across queries.** The count of queries with zero nDCG@10 falls from 453 at BM25 to 267 after one expansion and ends at 263 after three. Robotics has a median of zero in every round and a final mean of 21.64.
- **The reproduction ablations support thinking, accumulation, and repeated retrieval.** At six generation calls, three feedback rounds scored 34.7 versus 32.9 for six parallel samples in one round. The paired tests detected losses from removing thinking or accumulation. The reported tests did not detect a redundancy-filter effect or a difference among the five reproduced backbones after multiplicity correction.
- **The answer-level gains vary by benchmark.** BRIGHT short-answer judge scores increased by 10.2 points over BM25, with refusals falling from 309 to 159. Closed book led that prompt at 36.6 versus ThinkQE's 31.8. ThinkQE led BM25 by 2.2 points on the long-answer judge. CRUX-MultiNews gained 4.7 coverage points over BM25, while the DUC04 interval included zero. CAsT's paired report comparisons against BM25 and closed book had intervals that included zero. BrowseComp-Plus ThinkQE and BM25 each got 22 of 830 answers correct, compared with 10 closed book.
- **The surviving files cover more than the main report.** They include additional recall cutoffs, per-seed local results, adaptive and CoverageBench pilots, and DL19 semantic-similarity and reachability tables. Of 460 legacy run directories, 382 were empty at the time of the check. Several older reproduction and ablation results survive as draft tables. The corrected model-cache path contains model directories with uneven weight-file retention.

## Contents

- [Availability and source coverage](#availability-and-source-coverage)
- [TREC DL and BRIGHT retrieval](#trec-dl-and-bright-retrieval)
- [Reproduction ablations, significance and compute](#reproduction-ablations-significance-and-compute)
- [BRIGHT answer evaluation](#bright-answer-evaluation)
- [BrowseComp-Plus retrieval and answer evaluation](#browsecomp-plus-retrieval-and-answer-evaluation)
- [CoverageBench retrieval and reports](#coveragebench-retrieval-and-reports)
- [AdaThinkQE on BRIGHT](#adathinkqe-on-bright)
  - [Per-query score distributions](#per-query-score-distributions)
- [Retrieval dynamics and query difficulty](#retrieval-dynamics-and-query-difficulty)
  - [Detailed retrieval dynamics results](../retrieval_behavior_analysis/README.md)
- [Scratch run metrics and artifact index](#scratch-run-metrics-and-artifact-index)

## Availability and source coverage

| Requested location | Status on this account | Available replacement or contents |
| --- | --- | --- |
| `/scratch-shared/scur0900/thinkqe/shared_data/topics-and-qrels` | Directory exists and is empty | [DL19/DL20 topic and qrel files](/scratch-shared/scur0915/embedding_analysis/ground_truth_test/fresh_download) and [combined qrels CSV](/scratch-shared/scur0915/embedding_analysis/ground_truth_qrels.csv) |
| `/scratch-shared/scur0900/thinkqeinkqe/pyserini_cache` | Path absent | [Corrected Pyserini cache](/scratch-shared/scur0900/thinkqe/pyserini_cache) contains the MS MARCO passage Lucene index and jtreceval. Experiment metrics are under the output directories. |
| `/scratch-shared/sscur0900/thinkqehf_cache` | Path absent | [Corrected Hugging Face cache](/scratch-shared/scur0900/thinkqe/hf_cache/hub). See the weight-file audit below. |
| `/scratch-shared/scur0900/thinkqe/outputs` | Directory readable | Per-round outputs for R1-Distill-Qwen-14B, Qwen3-8B and Qwen3.8-27B, plus surviving baseline and ablation artifacts. See the run inventory for missing metrics. |
| `/scratch-shared/scur0920/thinkqe/outputs` | Directory readable | Qwen3.6 API TREC DL and BRIGHT, BRIGHT RAG, both CRUX datasets, CAsT 2020, BrowseComp-Plus local retrieval and RAG. The stopped `browsecomp_Qwen3.6__batched_s0` folder is permission denied. |
| `/scratch-shared/araudvee/thinkqe/outputs` | Directory readable from this account | AdaThinkQE production, exploratory and incomplete runs. |
| `/scratch-shared/scur0915/embedding_analysis` | Directory readable | DL19 retrieval dynamics and the DL19/DL20 judgment copies. The [SBERT FAISS index](/scratch-shared/scur0915/msmarco-sbert) resolves to a readable cache directory. |
| `/scratch-shared/scur0915/retrieval_analysis` and `/scratch-shared/scur0915/retrieval_analysis_bright` | Documented output directories readable | [DL19/DL20 analysis](/scratch-shared/scur0915/retrieval_analysis) and [BRIGHT API analysis](/scratch-shared/scur0915/retrieval_analysis_bright/bright_Qwen3.6_standard_k5_s0_r0-1-2-3) include validation, confidence intervals, paired tests, future-gain correlations, and figures. |
| `/scratch-shared/scur0900/thinkqe/shared_data/bright_data` | Qrels and index directories accessible. Shared query folder is empty. | [Working-tree query TSVs](bright/data/pyserini_queries/) and [working-tree qrel TSVs](bright/data/pyserini_qrels/) include the seven StackExchange domains and five additional BRIGHT domains. |
| Other owner-restricted locations | Permission denied | The `scur0900/thinkqe` parent cannot be listed, but known child paths can be traversed. The `scur0920` model, Pyserini and API caches, CoverageBench data folder, and the other users' source home folders are also restricted. |

### Git refs reviewed

| Ref | Commit | Result-bearing material |
| --- | --- | --- |
| `origin/main` | `695546e` | [ThinkQE results report](https://github.com/damidirad/Think_QE_IR2/blob/695546e9bc906ed52e5f1b342ccaf6907b7cdbb4/snellius/RESULTS_Qwen3.6.md) with full draft and extension tables. The [scratch report](/scratch-shared/scur0920/thinkqe/outputs/RESULTS_Qwen3.6.md) agrees on result tables. Git adds the dedicated log locations. |
| `main` | `c0c5df7` | Earlier local tip with BrowseComp-Plus preparation and trajectory checks. |
| `extensions/adaptive_rounds` and `origin/extensions/adaptive_rounds` | `bd9a379` plus working tree | [AdaThinkQE BRIGHT report](snellius/ADATHINKQE_BRIGHT_RESULTS.md) and current Snellius output files. |
| `analysis/thinkqe-retrieval-behavior` | `352b830` | [BRIGHT query-difficulty CSVs](https://github.com/damidirad/Think_QE_IR2/tree/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results) and the earlier [DL19 pipeline](https://github.com/damidirad/Think_QE_IR2/tree/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/retrieval_dynamics). |
| `origin/analysis/thinkqe-retrieval-behavior` | `f61bdc6` | [DL19/DL20 API dynamics](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_comp/README.md), [BRIGHT API dynamics](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/README.md), and [local BRIGHT per-query score distributions](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/README.md). The earlier query-difficulty CSVs are identical at both tips. |
| `origin/reproduction` | `14c53b0` | Reproduction setup and generation scripts. The result rows come from the draft tables and the surviving scratch files. |
| Configured `upstream/main` | `bd4a643` | Original ThinkQE code and README. Published reference rows below are reproduced as reported in the project results report. |

### TREC passage topics and judgments

| Dataset | Topic file | Topics in file | Qrel file | Judged topics | Judgments | Grade 0 | Grade 1 | Grade 2 | Grade 3 | Combined CSV match |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DL19 | [topics.dl19-passage.txt](/scratch-shared/scur0915/embedding_analysis/ground_truth_test/fresh_download/topics.dl19-passage.txt) | 43 | [qrels.dl19-passage.txt](/scratch-shared/scur0915/embedding_analysis/ground_truth_test/fresh_download/qrels.dl19-passage.txt) | 43 | 9260 | 5158 | 1601 | 1804 | 697 | Exact |
| DL20 | [topics.dl20.txt](/scratch-shared/scur0915/embedding_analysis/ground_truth_test/fresh_download/topics.dl20.txt) | 200 | [qrels.dl20-passage.txt](/scratch-shared/scur0915/embedding_analysis/ground_truth_test/fresh_download/qrels.dl20-passage.txt) | 54 | 11386 | 7780 | 1940 | 1020 | 646 | Exact |

The 20,646 normalized judgment rows matched the combined CSV exactly across both datasets. The DL20 topic file includes 146 additional topics beyond the 54 with passage judgments. Queries and labels for BRIGHT are available as ignored TSVs in this checkout. The seven shared BRIGHT qrels were also checked against the repository copies.

### BRIGHT judgment versions

The legacy runs use the shared scur0900 BRIGHT qrels. The Qwen3.6 API and AdaThinkQE scores checked here use the working-tree qrels. The judgment counts differ in four domains. The last two columns re-score the **same Qwen3.6 API round-0 ranking** against both judgment sets. This isolates the effect of the labels and reproduces the differences in the reported BM25 nDCG@10 after rounding. Use each run’s own round-0 score when calculating its gain.

| Domain | Shared judgments | Working-tree judgments | Shared only | Working tree only | BM25 nDCG@10, shared qrels | BM25 nDCG@10, working-tree qrels |
| --- | --- | --- | --- | --- | --- | --- |
| biology | 372 | 391 | 2 | 21 | 18.24 | 18.45 |
| earth_science | 585 | 588 | 1 | 4 | 27.91 | 28.45 |
| economics | 800 | 800 | 0 | 0 | 16.45 | 16.45 |
| psychology | 692 | 692 | 0 | 0 | 13.42 | 13.42 |
| robotics | 520 | 521 | 0 | 1 | 10.91 | 10.91 |
| stackoverflow | 478 | 569 | 0 | 91 | 16.26 | 16.60 |
| sustainable_living | 576 | 576 | 0 | 0 | 16.13 | 16.13 |

### Hugging Face cache audit

| Owner | Model cache entry | Weight entries | Resolvable weights | Shards in weight index | Status |
| --- | --- | --- | --- | --- | --- |
| scur0900 | [Qwen/Qwen3-14B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--Qwen--Qwen3-14B) | 0 | 0 | — | No weight snapshot entries |
| scur0900 | [Qwen/Qwen3-8B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--Qwen--Qwen3-8B) | 0 | 0 | — | No weight snapshot entries |
| scur0900 | [Qwen/Qwen3.8-27B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--Qwen--Qwen3.8-27B) | 18 | 0 | — | Snapshot weight links have missing targets |
| scur0900 | [deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--deepseek-ai--DeepSeek-R1-Distill-Qwen-1.5B) | 0 | 0 | — | No weight snapshot entries |
| scur0900 | [deepseek-ai/DeepSeek-R1-Distill-Qwen-14B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--deepseek-ai--DeepSeek-R1-Distill-Qwen-14B) | 0 | 0 | — | No weight snapshot entries |
| scur0900 | [microsoft/Phi-4-reasoning](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--microsoft--Phi-4-reasoning) | 0 | 0 | — | No weight snapshot entries |
| scur0900 | [open-thoughts/OpenThinker2-7B](/scratch-shared/scur0900/thinkqe/hf_cache/hub/models--open-thoughts--OpenThinker2-7B) | 0 | 0 | — | No weight snapshot entries |
| araudvee | [Qwen/Qwen3-Embedding-0.6B](/scratch-shared/araudvee/thinkqe/hf_cache/hub/models--Qwen--Qwen3-Embedding-0.6B) | 1 | 1 | — | Weight file present |
| araudvee | [Qwen/Qwen3.6-27B-FP8](/scratch-shared/araudvee/thinkqe/hf_cache/hub/models--Qwen--Qwen3.6-27B-FP8) | 66 | 66 | 66 | All indexed shards present |

This checks filesystem targets and shard counts. Model loading was outside the inventory.

## TREC DL and BRIGHT retrieval

### TREC DL19 and DL20

BM25 plus three expansion rounds. Metrics are on the 0–100 scale. The rows marked Paper reproduce Table 3 of the original work as quoted by the project report. Local reproductions are means ± standard deviations over three seeds. Qwen3.8-27B gives three-seed means and Qwen3.6 API uses seed 0. The final column is the difference from the paper's nDCG@10 for DL19 / DL20. DL19 has 43 judged queries and DL20 has 54. MAP and recall count relevance grades ≥ 2. nDCG uses graded judgments.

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

† Phi-4-reasoning uses the `</think>` delimiter without requiring a following newline. § RM3 uses 10 feedback documents, 10 terms and original-query weight 0.5.

**Qwen3.6 API by round**

| Round | DL19 nDCG@10 | DL19 MAP | DL19 R@1k | DL20 nDCG@10 | DL20 MAP | DL20 R@1k |
|---|---|---|---|---|---|---|
| 0 (BM25) | 50.6 | 30.1 | 75.0 | 48.0 | 28.6 | 78.6 |
| 1 | 65.9 | 44.5 | 88.7 | 66.8 | 45.2 | 88.2 |
| 2 | 66.9 | 45.7 | 89.1 | 66.5 | 45.2 | 88.5 |
| 3 | 67.4 | 46.0 | 89.0 | 67.7 | 46.1 | 88.7 |

| Round | DL19 nDCG@5 | DL19 R@5 | DL19 R@10 | DL20 nDCG@5 | DL20 R@5 | DL20 R@10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (BM25) | 52.78 | 11.4 | 17.5 | 50.67 | 15.8 | 24.7 |
| 1 | 68.46 | 15.5 | 23.6 | 69.32 | 23.7 | 35.6 |
| 2 | 68.82 | 15.5 | 24.6 | 70.22 | 24.3 | 34.5 |
| 3 | 68.77 | 16.2 | 25.0 | 71.45 | 25.2 | 35.0 |

The added nDCG@5 scores use official trec_eval, on the same 0–100 scale as the other columns. [Per-query validation and scores](/scratch-shared/scur0915/retrieval_analysis/official_ndcg/20261209_145424_242294) · [Paired round comparisons](../retrieval_behavior_analysis/retrieval_dynamics_comp/README.md#4-detailed-results)

### BRIGHT StackExchange

Final nDCG@10 on the 0–100 scale. The average gives each domain equal weight. Reported standard deviations are across three seeds. Qwen3.6 API uses one seed.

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
| Qwen3.6 (API) | API, seed 0 | 56.7 | 58.1 | 29.2 | 38.4 | 23.6 | 30.4 | 28.4 | 37.8 |
| Qwen3.6-27B-FP8, fixed three rounds | Local vLLM, seed 0 | 56.17 | 58.92 | 28.90 | 38.67 | 21.64 | 32.19 | 29.57 | 38.01 |

The API and local vLLM rows each represent a single run at seed 0. The local scores come from the [fixed-round results and per-query distributions](#fixed-round-thinkqe-by-expansion-round).

‡ The original Qwen3-14B Stack Overflow cell was reported as 16.1 and the reproduction as 28.6. Substituting 28.6 into the paper row would move its average to 35.4. The cause of the discrepancy is unverified. The BRIGHT judgment versions account for the differences between the draft BM25 row and the Qwen3.6 API round-0 scores. The matched Qwen3.6 baseline is in the next table.

**Qwen3.6 API by round, nDCG@10 / R@100**

| Round | biology | earth_sci | economics | psychology | robotics | stackoverflow | sust_living | average |
|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 18.4 / 42.1 | 28.4 / 60.0 | 16.4 / 40.8 | 13.4 / 37.7 | 10.9 / 37.1 | 16.6 / 41.0 | 16.1 / 42.0 | 17.2 / 42.9 |
| 1 | 56.1 / 83.0 | 57.9 / 80.1 | 28.9 / 58.5 | 38.1 / 69.6 | 21.1 / 52.8 | 29.2 / 63.9 | 27.4 / 65.2 | 37.0 / 67.6 |
| 2 | 57.2 / 82.9 | 57.8 / 79.2 | 28.7 / 57.1 | 39.4 / 69.4 | 22.8 / 53.4 | 30.1 / 63.7 | 28.6 / 64.8 | 37.8 / 67.2 |
| 3 | 56.7 / 81.9 | 58.1 / 79.5 | 29.2 / 58.2 | 38.4 / 71.5 | 23.6 / 56.5 | 30.4 / 62.3 | 28.4 / 65.0 | 37.8 / 67.8 |

**Qwen3.6 API by round, R@5 / R@10**

| Round | biology | earth_sci | economics | psychology | robotics | stackoverflow | sust_living | average |
|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 16.4 / 22.4 | 24.7 / 32.9 | 10.8 / 17.7 | 11.1 / 15.8 | 10.3 / 14.5 | 14.3 / 19.8 | 12.7 / 20.7 | 14.3 / 20.6 |
| 1 | 47.6 / 59.2 | 49.1 / 59.7 | 23.4 / 31.5 | 37.1 / 46.6 | 20.5 / 24.1 | 23.2 / 33.9 | 26.7 / 34.8 | 32.5 / 41.4 |
| 2 | 49.1 / 59.8 | 48.8 / 59.1 | 22.2 / 33.2 | 36.2 / 46.5 | 22.3 / 25.4 | 24.1 / 33.8 | 27.8 / 35.4 | 32.9 / 41.9 |
| 3 | 48.8 / 60.0 | 48.5 / 59.3 | 23.7 / 32.3 | 35.6 / 45.7 | 21.1 / 27.5 | 24.3 / 34.0 | 27.3 / 35.5 | 32.8 / 42.0 |

The Qwen3.6 API runs used two expansions per round, temperature 0.7, accumulation, five feedback passages, passage filtering, and λ = 3. Pyserini 0.22.1 retrieved 1,000 documents per round. The report records four truncated generations out of 4,494 BRIGHT generations. Mean completion length was 2.8–3.7K tokens on BRIGHT and about 1.7K on TREC DL. The API seed is best-effort. The five other BRIGHT domains have working-tree input TSVs. The checked outputs contained no results for AoPS, LeetCode, Pony, TheoremQA Questions, or TheoremQA Theorems.

## Reproduction ablations, significance and compute

### Ablations on seven BRIGHT domains

R1-Distill-Qwen-14B, mean ± standard deviation over three local seeds. Calls count expansions per query. The paired randomization test used 20,000 permutations over 749 per-query averages across seeds and Holm correction over seven pre-specified comparisons.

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

ᵃ Compared with k = 2. ᵇ Compared with the same number of calls spread over multiple retrieval rounds. The uncorrected p-values were 0.67 for removing the filter and 0.88 for removing both components.

![BRIGHT nDCG at 10 for sequential feedback rounds and parallel samples at the same sample budgets](assets/bright_parallel_vs_sequential.png)

The blue line shows sequential feedback rounds with two samples per round. The orange line shows an equal number of samples in a single round. The plotted means and error bars use the three-seed reproduction results in the table above. [PDF](assets/bright_parallel_vs_sequential.pdf)

### Query repetition weight λ

A larger λ increases the relative weight of the expansions. Local values are three-seed means ± standard deviations.

| λ | Paper | Ours | Δ |
|---|---|---|---|
| 1 | 30.1 | 29.8 ± 0.5 | −0.3 |
| 2 | 33.3 | 33.3 ± 0.2 | 0.0 |
| 3 (default) | 34.9 | 34.7 ± 0.0 | −0.2 |
| 4 | 35.1 | 34.9 ± 0.6 | −0.2 |
| 5 | 35.1 | 35.7 ± 0.4 | +0.6 |
| 6 | 35.2 | 35.7 ± 0.1 | +0.5 |

### Pairwise comparisons

Each entry is row model minus column model, followed by the Holm-adjusted p-value. The values in model labels pool 749 queries across domains after averaging their three seeds. The earlier BRIGHT table weights seven domains equally.

| | R1 (34.8) | Q3-8B (35.1) | Q3-14B (35.4) | OT2 (34.1) |
|---|---|---|---|---|
| Q3-8B (35.1) | +0.3 (1.00) | | | |
| Q3-14B (35.4) | +0.6 (1.00) | +0.3 (1.00) | | |
| OT2 (34.1) | −0.7 (0.98) | −1.0 (0.19) | −1.3 (0.07) | |
| Phi-4 (35.7) | +0.9 (0.69) | +0.6 (1.00) | +0.3 (1.00) | +1.6 (0.07) |

R1 = R1-Distill-Qwen-14B, Q3 = Qwen3, OT2 = OpenThinker2-7B, and Phi-4 = Phi-4-reasoning.

### Compute on one H100

R1-Distill-Qwen-14B, BM25 and three expansion rounds. The unbatched latency marked with an asterisk is from original Table 14 and is used to estimate total unbatched time. The 846-query totals cover a seed across nine benchmark datasets.

| | Unbatched | Batched | Speed-up |
|---|---|---|---|
| Generation / query | 45.4 s * | 2.3 s | ≈ 20× |
| DL19 job (wall clock) | ≈ 35 min | 8.5 min | ≈ 4× |
| One seed, 9 datasets | ≈ 12 GPU-h | 2.3 GPU-h | ≈ 5× |
| DL19 nDCG@10 | 66.1 | 66.9 ± 0.7 | – |

## BRIGHT answer evaluation

The reader is Qwen3.6 API with one answer sample per query, temperature 0.6. gpt-oss-120b scores coverage of the gold reference on a 0–100 scale. Each retrieval condition uses five documents and the same 749 queries. Full StackExchange references lead to zero exact matches across the conditions. Short answers use the FlashRAG prompt and refusal counts come from a regex. Long answers use the BRIGHT QA prompt.

### Short and long ThinkQE answers by domain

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

### Baselines and paired tests

Closed book provides zero documents. BM25 and ThinkQE provide round 0 and round 3 top-five documents, respectively. Averages weight domains equally. The judge-by-domain table gives short / long scores. The paired table gives point differences, 95% query bootstrap intervals, Wilcoxon p-values, and the number of domains where the first condition leads. These intervals reflect query variation from one answer sample per condition.

| Condition | Short: F1 | Short: BERTScore raw | Short: Judge | Short: refusals | Long: F1 | Long: BERTScore raw | Long: Judge |
|---|---|---|---|---|---|---|---|
| Closed book | **12.8** | 78.9 | **36.6** | 3 | 18.4 | 80.1 | 64.3 |
| BM25 top 5 | 9.2 | 80.2 | 21.6 | 309 (41%) | 19.0 | 80.5 | 63.6 |
| ThinkQE top 5 | 12.0 | 80.6 | 31.8 | 159 (21%) | **19.4** | 80.4 | **65.7** |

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

| Comparison | Short: Judge | Short: F1 | Long: Judge | Long: F1 |
|---|---|---|---|---|
| ThinkQE − BM25 | **+10.2** [+8.4, +12.1], p<1e-20, 7/7 | **+2.8** [+2.3, +3.3], p<1e-20, 6/7 | **+2.2** [+0.5, +3.9], p=0.04, 5/7 | **+0.4** [+0.2, +0.6], p=2e-4, 6/7 |
| ThinkQE − closed book | −4.9 [−7.1, −2.5], p=3e-6, 0/7 | −0.8 [−1.5, −0.1], p=0.10, 2/7 | +1.4 [−0.4, +3.3], p=0.77, 4/7 | **+1.0** [+0.8, +1.2], p<1e-18, 7/7 |
| Closed book − BM25 | +15.1 [+12.8, +17.3], p<1e-30, 7/7 | +3.6 [+2.9, +4.3], p<1e-20, 7/7 | +0.7 [−1.1, +2.5], p=0.11, 4/7 | −0.6 [−0.9, −0.4], p=4e-8, 0/7 |

### Answer and reference lengths

Each cell gives median / mean / 90th percentile / maximum words across 749 questions.

| | Short prompt | Long prompt |
|---|---|---|
| **Gold answer** (same for both) | 164 / 239 / 487 / 7,926 | same |
| Answer: closed book | 47 / 64 / 136 / 814 | 710 / 717 / 993 / 1,389 |
| Answer: BM25 top 5 | 16 / 29 / 71 / 230 | 685 / 688 / 951 / 1,374 |
| Answer: ThinkQE top 5 | 29 / 40 / 88 / 270 | 678 / 680 / 946 / 1,380 |
| Reasoning before the answer | ~1,200–1,300 median | ~1,200–1,350 median |

The main report records zero empty ThinkQE answers, one truncated ThinkQE long answer, and 15 empty short and two empty long closed-book answers due to the token cap. The scratch appendix gives full metrics for each baseline, prompt and domain.

## BrowseComp-Plus retrieval and answer evaluation

The 830-query production retrieval run uses local DeepSeek-R1-0528-Qwen3-8B. Evidence qrels and gold qrels measure different document sets. The three answer conditions share the Qwen3.6 reader and gpt-oss-120b judge. Accuracy uses the BrowseComp-Plus grader. Evidence and gold in the top five count the percentage of topics with at least one such document. Empty outputs count as wrong.

| Round | Evidence: nDCG@10 | Evidence: R@5 | Evidence: R@10 | Evidence: R@100 | Evidence: R@1000 | Gold: nDCG@10 | Gold: R@5 | Gold: R@10 | Gold: R@100 | Gold: R@1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 (BM25) | 1.63 | 1.18 | 1.73 | 4.66 | 13.65 | 1.66 | 1.39 | 2.06 | 6.10 | 17.28 |
| 1 | 1.80 | 1.31 | 1.68 | 4.56 | 13.09 | 1.96 | 2.10 | 2.58 | 6.68 | 17.74 |
| 2 | 1.91 | 1.38 | 1.78 | 4.62 | 12.28 | 2.23 | 2.14 | 2.82 | 6.78 | 16.05 |
| 3 | **2.05** | **1.50** | **1.93** | **4.99** | 12.17 | **2.48** | **2.53** | **3.13** | **6.99** | 16.05 |

| Condition | Accuracy | Correct | Calib. error | Mean conf. | EM | F1 | BERTScore (raw) | Cite prec. | Cite rec. | Evid. in top 5 | Gold in top 5 | Empty answers (32K cap / API error) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Closed book | 1.2 | 10 | 59.5 | 66.4 | 1.0 | 4.2 | 72.4 | – | – | – | – | 108 (73 / 35) |
| BM25 top 5 (round 0) | 2.7 | 22 | 56.5 | 64.6 | 1.4 | 5.2 | 74.2 | 14.7 | 0.8 | 4.8 | 2.9 | 86 (73 / 7) |
| ThinkQE top 5 (round 3) | 2.7 | 22 | 56.5 | 64.9 | 1.7 | 4.6 | 74.9 | 14.2 | 1.2 | 5.4 | 4.0 | 79 (64 / 12) |

### Exact paired McNemar tests

| | Only the first correct | Only the second correct | Both correct | p |
|---|---|---|---|---|
| ThinkQE vs BM25 | 12 | 12 | 10 | 1.00 |
| ThinkQE vs closed book | 18 | 6 | 4 | 0.023 |
| BM25 vs closed book | 18 | 6 | 4 | 0.023 |

### Accuracy by gold passage availability

| Condition | Gold doc in top 5: queries | Accuracy | No gold doc: queries | Accuracy |
|---|---|---|---|---|
| BM25 top 5 | 24 | 50.0 (12) | 806 | 1.2 |
| ThinkQE top 5 | 33 | 39.4 (13) | 797 | 1.1 |

The report records a stopped Qwen3.6-backbone retrieval attempt, job 29750627. The completed RAG evaluation uses rankings from the local DeepSeek model. The paired tests and accuracy tie apply to this fixed top-five reading setup. The scratch appendix includes the 20-query retrieval smoke test and additional answer diagnostics. Aggregate scores are recorded here. BrowseComp-Plus topic text, answers and traces remain in their Snellius folders.

## CoverageBench retrieval and reports

### CRUX retrieval

CRUX uses 100 MultiNews and 50 DUC04 topics and a 565,015-passage news corpus. The released CoverageBench baselines use the same evaluator. nDCG uses binary document relevance, α-nDCG@20 rewards coverage of different nuggets with α = 0.5, StRec@20 is subtopic recall, and R@100 is document recall. Tables use the 0–100 scale.

**CRUX-MultiNews**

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

**CRUX-DUC04**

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

Expansion added 12.7 and 12.5 α-nDCG@20 points over the corresponding BM25 rows. The report records 900 generations, nine hitting the length cap and nine missing the thinking delimiter, plus 896 API requests and 22 retries across both runs.

### CRUX reports

The Qwen3.6 reader writes a short report given 20 passages. gpt-oss-120b scores each answerable sub-question and coverage counts ratings ≥ 3 on a 0–5 scale. The reference judge measures content overlap with the reference report. Oracle passages are labeled in the source.

| Condition | MultiNews: Coverage | MultiNews: ROUGE-1 | MultiNews: BERTScore raw | MultiNews: Ref. judge | DUC04: Coverage | DUC04: ROUGE-1 | DUC04: BERTScore raw | DUC04: Ref. judge |
|---|---|---|---|---|---|---|---|---|
| Closed book | 27.1 | 29.0 | 82.8 | 27.9 | 28.3 | 32.2 | 83.0 | 41.4 |
| BM25 top 20 (round 0) | 56.4 | 36.4 | 84.6 | 63.2 | 50.9 | **38.6** | 84.3 | 63.8 |
| ThinkQE top 20 (round 3) | **61.1** | **36.9** | 84.6 | **67.8** | **54.0** | 38.4 | 84.3 | **64.8** |
| Reference report (ceiling) | 95.6 | 100 | 100 | 100 | 94.6 | 100 | 100 | 99.6 |

| Comparison | MultiNews: Coverage | MultiNews: Ref. judge | DUC04: Coverage | DUC04: Ref. judge |
|---|---|---|---|---|
| ThinkQE − BM25 | **+4.7** [+1.5, +7.8], p=0.009, 36/17 | **+4.7** [+1.0, +8.5], p=0.006 | +3.1 [−2.1, +7.9], p=0.15, 24/17 | +1.0 [−5.0, +6.4], p=0.41 |
| ThinkQE − closed book | +34.0, p<1e-14, 82/5 | +40.0, p<1e-14 | +25.7, p<1e-7, 47/1 | +23.4, p<1e-6 |
| BM25 − closed book | +29.3, p<1e-13, 78/5 | +35.4, p<1e-13 | +22.6, p<1e-6, 42/3 | +22.4, p<1e-6 |

The paired tests use a 95% topic bootstrap interval and a Wilcoxon signed-rank p-value. The draft's judge check on reference reports is 95.6 / 94.6 coverage for gpt-oss-120b versus 94.5 / 93.1 for Llama-3.3-70B, with threshold decisions agreeing on 93% / 92% for MultiNews / DUC04.

### CAsT 2020 retrieval

CAsT has 25 topics. ThinkQE used Pyserini's prebuilt `cast2019` index. The CoverageBench paper used a collection with a slightly different document count and its BM25 results differ from the matched ThinkQE round-0 baseline.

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

### CAsT 2020 reports

The report judge rates nugget coverage. The oracle uses the canonical passage for each turn. The three main conditions are statistically tied on the 25-topic set.

| Condition | Coverage | Mean rating (0–5) | Words |
|---|---|---|---|
| Closed book | 43.7 | 2.5 | 268 |
| BM25 top 20 | 43.9 | 2.2 | 280 |
| ThinkQE top 20 | 41.6 | 2.3 | 281 |
| Canonical passages (upper bound) | **61.1** | 3.0 | 277 |

| Comparison | Coverage difference | 95% CI | p | Topics better/worse |
|---|---|---|---|---|
| ThinkQE − BM25 | −2.2 | [−9.2, +4.8] | 0.29 | 7/9 |
| ThinkQE − closed book | −2.1 | [−9.8, +4.6] | 0.47 | 8/6 |
| Canonical passages − ThinkQE | **+19.5** | [+9.9, +29.6] | 0.003 | 16/2 |

The scratch appendix adds graded nDCG@20 for CRUX and CAsT as well as all full and five-topic pilot report metrics.

## AdaThinkQE on BRIGHT

Seven production runs used local `Qwen/Qwen3.6-27B-FP8` through vLLM with seed 0, temperature 0.7, two samples per expansion round, five feedback passages, passage filtering, and accumulated expansions. BM25 is round 0. Ranking convergence stops at top-10 Jaccard ≥ 0.80, with a cap of three expansion rounds.

The local runs originally configured with lexical gain at 0.10 are reported as **ThinkQE (fixed 3 rounds), Qwen3.6-27B-FP8**. All 749 queries reached the cap and the seven-domain mean was 38.01 nDCG@10. The API reference in the table comes from a separate run. [Local baseline results and lexical-gain analysis](snellius/bright_lexical_gain/README.md)

### Retrieval quality

nDCG@10 ranges from 0 to 100. Each cell gives the mean followed by the population standard deviation (SD). Domain and pooled rows measure spread across queries. The macro row weights the seven domain means equally and its SD measures spread across those means. Each configuration uses one seed. Bold marks the highest displayed nDCG@10 in each row.

| BRIGHT domain | Queries | BM25 | AdaThinkQE (ranking convergence) | AdaThinkQE (lexical gain) | AdaThinkQE (semantic novelty) | ThinkQE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 103 | 18.45 (SD 26.45) | 56.40 (SD 35.92) | 56.43 (SD 35.84) | 56.14 (SD 36.11) | **56.69 (SD 35.47)** |
| Earth Science | 116 | 28.45 (SD 30.55) | 58.60 (SD 34.56) | 58.95 (SD 34.22) | **59.00 (SD 34.30)** | 58.05 (SD 34.30) |
| Economics | 103 | 16.45 (SD 29.10) | **29.40 (SD 34.10)** | 28.92 (SD 34.52) | 28.67 (SD 34.47) | 29.19 (SD 34.41) |
| Psychology | 101 | 13.42 (SD 27.34) | **40.97 (SD 36.57)** | 39.02 (SD 36.33) | 39.73 (SD 36.25) | 38.43 (SD 35.68) |
| Robotics | 101 | 10.91 (SD 21.49) | 22.57 (SD 30.64) | 21.36 (SD 29.47) | 21.63 (SD 30.03) | **23.59 (SD 31.87)** |
| Stack Overflow | 117 | 16.60 (SD 28.89) | **33.08 (SD 34.11)** | 31.31 (SD 33.07) | 31.39 (SD 33.08) | 30.40 (SD 33.71) |
| Sustainable Living | 108 | 16.13 (SD 26.69) | 28.81 (SD 32.77) | 29.16 (SD 31.96) | **29.40 (SD 32.20)** | 28.40 (SD 31.66) |
| **Seven-domain macro mean** | 749 | 17.20 (SD 5.13) | **38.55 (SD 13.04)** | 37.88 (SD 13.43) | 37.99 (SD 13.34) | 37.82 (SD 13.02) |
| **All queries pooled** | 749 | 17.40 (SD 27.94) | **38.76 (SD 36.56)** | 38.10 (SD 36.29) | 38.22 (SD 36.38) | 38.01 (SD 36.33) |

The fixed-round reference uses round-3 rankings from the separately generated Qwen3.6 API ThinkQE runs. Both conditions use the same domain queries and judgments. AdaThinkQE averages +0.73 nDCG@10 points across domains in this comparison. The runs used different serving backends and generation trajectories, so the score difference cannot be attributed to early stopping alone.

The lexical-gain column replays the 0.50 cutoff on the saved local Qwen3.6-27B-FP8 trajectories. It stops 596 queries after round 2 and saves 26.52% of expansion rounds. The seven-domain mean is **37.88 nDCG@10**, 0.13 points below the matched local fixed-three-round baseline of 38.01. [Lexical threshold replay](snellius/bright_lexical_gain/threshold_sweep.csv)

The semantic-novelty column replays the **0.050** cutoff on the same saved local trajectories using the prebuilt Reason-Embed passage vectors. Its seven-domain mean is **37.99 nDCG@10**, 0.02 points below the matched local baseline of 38.01. [Semantic threshold replay](snellius/bright_semantic_novelty/threshold_sweep.csv)

### Fixed-round ThinkQE by expansion round

These scores come from the local **ThinkQE (fixed 3 rounds)** run with Qwen3.6-27B-FP8 at seed 0. Round 0 applies BM25 to the original query. Rounds 1–3 apply BM25 after each expansion. All 749 queries completed every round. nDCG@10 is on a 0–100 scale, and the mean gives each split equal weight. Bold marks the highest score in each row.

![Fixed-round ThinkQE nDCG at 10 by round for all BRIGHT splits](snellius/bright_fixed_round_ndcg.png)

| BRIGHT split | Queries | Round 0 (BM25) | Round 1 | Round 2 | Round 3 | R3 median | R3 SD | R3 zero-score queries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 103 | 18.45 | 55.79 | **56.43** | 56.17 | 69.34 | 36.10 | 21.36% |
| Earth Science | 116 | 28.45 | 58.11 | **59.00** | 58.92 | 61.71 | 34.24 | 11.21% |
| Economics | 103 | 16.45 | 28.73 | **28.98** | 28.90 | 11.28 | 34.39 | 48.54% |
| Psychology | 101 | 13.42 | **39.23** | 38.98 | 38.67 | 31.55 | 36.39 | 33.66% |
| Robotics | 101 | 10.91 | 20.53 | **22.14** | 21.64 | 0.00 | 30.21 | 55.45% |
| Stack Overflow | 117 | 16.60 | 29.60 | 31.27 | **32.19** | 26.41 | 33.29 | 40.17% |
| Sustainable Living | 108 | 16.13 | 28.06 | 28.70 | **29.57** | 17.72 | 32.24 | 37.96% |
| **Seven-split mean** | **749** | 17.20 | 37.15 | 37.93 | **38.01** | — | — | — |

The first expansion improved nDCG@10 on every split and raised the mean by **19.95 points**. Rounds 2 and 3 added **0.86 points** combined. Stack Overflow and Sustainable Living improved from round 2 to round 3, while the other five splits peaked earlier. [Saved metrics and run paths](snellius/bright_lexical_gain/fixed_round_baseline.csv)

#### Per-query score distributions

The violin widths show score density. Diamonds represent means, circles represent medians, and vertical bars span the interquartile range. The R3 SD in the table above is the population SD across queries within each split. The first round reduced the zero-score share in every domain. In Biology the mean and median rose from R1 to R2 while the zero-score share also rose from 19.42% to 21.36%.

![Per-query nDCG at 10 distributions across four rounds and seven BRIGHT domains](assets/bright_ndcg_distributions.png)

[PDF](assets/bright_ndcg_distributions.pdf) · [Branch analysis](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/README.md) · [Full statistics CSV](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/distribution_summary.csv) · [Per-query inputs](https://github.com/damidirad/Think_QE_IR2/tree/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/input)

Individual domain plots · [Biology](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/biology_ndcg_distribution.png) · [Earth Science](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/earth_science_ndcg_distribution.png) · [Economics](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/economics_ndcg_distribution.png) · [Psychology](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/psychology_ndcg_distribution.png) · [Robotics](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/robotics_ndcg_distribution.png) · [Stack Overflow](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/stackoverflow_ndcg_distribution.png) · [Sustainable Living](https://github.com/damidirad/Think_QE_IR2/blob/f61bdc6868e589304ea935273cf60025afd438c3/retrieval_dynamics_bright/query_score_distributions/figures/sustainable_living_ndcg_distribution.png)

<details>
<summary>Per-domain descriptive statistics for all 28 domain-round groups</summary>

| Domain | Round | Queries | Mean | Median | SD | Q1 | Q3 | Zero | Perfect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 0 | 103 | 18.45 | 0.00 | 26.45 | 0.00 | 32.82 | 57.28% | 2.91% |
| Biology | 1 | 103 | 55.79 | 63.09 | 35.80 | 26.41 | 87.06 | 19.42% | 13.59% |
| Biology | 2 | 103 | 56.43 | 69.34 | 35.85 | 26.03 | 85.64 | 21.36% | 12.62% |
| Biology | 3 | 103 | 56.17 | 69.34 | 36.10 | 20.92 | 84.95 | 21.36% | 12.62% |
| Earth Science | 0 | 116 | 28.45 | 20.94 | 30.55 | 0.00 | 49.75 | 38.79% | 4.31% |
| Earth Science | 1 | 116 | 58.11 | 61.31 | 33.41 | 31.22 | 90.94 | 11.21% | 16.38% |
| Earth Science | 2 | 116 | 59.00 | 61.74 | 34.38 | 30.22 | 93.04 | 12.07% | 18.97% |
| Earth Science | 3 | 116 | 58.92 | 61.71 | 34.24 | 30.26 | 91.97 | 11.21% | 18.10% |
| Economics | 0 | 103 | 16.45 | 0.00 | 29.10 | 0.00 | 18.46 | 60.19% | 6.80% |
| Economics | 1 | 103 | 28.73 | 11.28 | 33.96 | 0.00 | 60.24 | 47.57% | 6.80% |
| Economics | 2 | 103 | 28.98 | 9.55 | 34.52 | 0.00 | 56.53 | 47.57% | 5.83% |
| Economics | 3 | 103 | 28.90 | 11.28 | 34.39 | 0.00 | 52.72 | 48.54% | 6.80% |
| Psychology | 0 | 101 | 13.42 | 0.00 | 27.34 | 0.00 | 13.57 | 71.29% | 3.96% |
| Psychology | 1 | 101 | 39.23 | 33.33 | 36.71 | 0.00 | 63.90 | 32.67% | 12.87% |
| Psychology | 2 | 101 | 38.98 | 33.33 | 36.32 | 0.00 | 63.69 | 32.67% | 10.89% |
| Psychology | 3 | 101 | 38.67 | 31.55 | 36.39 | 0.00 | 63.69 | 33.66% | 9.90% |
| Robotics | 0 | 101 | 10.91 | 0.00 | 21.49 | 0.00 | 13.89 | 71.29% | 1.98% |
| Robotics | 1 | 101 | 20.53 | 0.00 | 30.22 | 0.00 | 35.62 | 59.41% | 4.95% |
| Robotics | 2 | 101 | 22.14 | 0.00 | 30.94 | 0.00 | 38.69 | 55.45% | 4.95% |
| Robotics | 3 | 101 | 21.64 | 0.00 | 30.21 | 0.00 | 42.29 | 55.45% | 3.96% |
| Stack Overflow | 0 | 117 | 16.60 | 0.00 | 28.89 | 0.00 | 22.01 | 64.96% | 5.13% |
| Stack Overflow | 1 | 117 | 29.60 | 21.84 | 33.10 | 0.00 | 49.35 | 42.74% | 5.98% |
| Stack Overflow | 2 | 117 | 31.27 | 24.74 | 33.04 | 0.00 | 55.31 | 39.32% | 5.98% |
| Stack Overflow | 3 | 117 | 32.19 | 26.41 | 33.29 | 0.00 | 61.31 | 40.17% | 5.13% |
| Sustainable Living | 0 | 108 | 16.13 | 0.00 | 26.69 | 0.00 | 22.57 | 62.04% | 3.70% |
| Sustainable Living | 1 | 108 | 28.06 | 15.94 | 32.48 | 0.00 | 50.00 | 38.89% | 6.48% |
| Sustainable Living | 2 | 108 | 28.70 | 17.72 | 31.62 | 0.00 | 50.00 | 37.96% | 5.56% |
| Sustainable Living | 3 | 108 | 29.57 | 17.72 | 32.24 | 0.00 | 54.57 | 37.96% | 5.56% |

</details>

### Stopping and generation work

| BRIGHT domain | Ranking convergence rounds 1 / 2 / 3 | Ranking convergence rounds | Lexical gain rounds 1 / 2 / 3 (replay) | Lexical gain rounds | Semantic novelty rounds 1 / 2 / 3 | Semantic novelty rounds | ThinkQE rounds 1 / 2 / 3 | ThinkQE rounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 3 / 66 / 34 | 2.30 (SD 0.52) | 0 / 75 / 28 | **2.27 (SD 0.44)** | 5 / 46 / 52 | 2.46 (SD 0.59) | 0 / 0 / 103 | 3.00 (SD 0.00) |
| Earth Science | 1 / 83 / 32 | 2.27 (SD 0.46) | 0 / 88 / 28 | **2.24 (SD 0.43)** | 7 / 59 / 50 | 2.37 (SD 0.59) | 0 / 0 / 116 | 3.00 (SD 0.00) |
| Economics | 4 / 69 / 30 | 2.25 (SD 0.52) | 0 / 86 / 17 | **2.17 (SD 0.37)** | 13 / 54 / 36 | 2.22 (SD 0.65) | 0 / 0 / 103 | 3.00 (SD 0.00) |
| Psychology | 1 / 72 / 28 | 2.27 (SD 0.46) | 0 / 83 / 18 | **2.18 (SD 0.38)** | 5 / 49 / 47 | 2.42 (SD 0.58) | 0 / 0 / 101 | 3.00 (SD 0.00) |
| Robotics | 5 / 58 / 38 | 2.33 (SD 0.56) | 0 / 81 / 20 | **2.20 (SD 0.40)** | 5 / 40 / 56 | 2.50 (SD 0.59) | 0 / 0 / 101 | 3.00 (SD 0.00) |
| Stack Overflow | 6 / 60 / 51 | 2.38 (SD 0.58) | 0 / 98 / 19 | **2.16 (SD 0.37)** | 12 / 47 / 58 | 2.39 (SD 0.67) | 0 / 0 / 117 | 3.00 (SD 0.00) |
| Sustainable Living | 4 / 73 / 31 | 2.25 (SD 0.51) | 0 / 85 / 23 | **2.21 (SD 0.41)** | 1 / 49 / 58 | 2.53 (SD 0.52) | 0 / 0 / 108 | 3.00 (SD 0.00) |
| **All queries** | 24 / 481 / 244 | 2.29 (SD 0.52) | 0 / 596 / 153 | **2.20 (SD 0.40)** | 48 / 344 / 357 | 2.41 (SD 0.61) | 0 / 0 / 749 | 3.00 (SD 0.00) |

Ranking convergence stopped **505 of 749 queries (67.4%)** before the cap. It used **1,718 expansion rounds** (3,436 generation samples), **529 fewer rounds (23.54%)** than the fixed three-round budget of 2,247. Stopping-round standard deviations are across queries. Bold marks the fewest mean rounds in each row.

The lexical-gain replay stopped **596 of 749 queries (79.6%)** after round 2. It would use **1,651 expansion rounds** (3,302 generation samples), saving **596 rounds (26.52%)** against the fixed three-round budget.

The semantic-novelty replay stopped **392 of 749 queries (52.3%)** before the cap. It would use **1,807 expansion rounds** (3,614 generation samples), saving **440 rounds (19.58%)** against the fixed three-round budget.

### Threshold replay comparison

All rows use the same fixed-three-round Qwen3.6-27B-FP8 trajectories. Each rule keeps the ranking from its first qualifying checkpoint in rounds 1 or 2. Queries that reach the cap use the round-3 ranking. Savings use the fixed budget of 2,247 expansion rounds, and nDCG@10 weights the seven splits equally. Bold marks the most rounds saved, the highest nDCG@10, and the largest change from baseline among the rows shown.

| Stopping rule | Threshold | Finish R1 / R2 / R3 | Expansion rounds saved | Mean nDCG@10 | Δ vs. fixed 3 rounds |
|---|---:|---:|---:|---:|---:|
| Fixed 3 rounds | — | 0 / 0 / 749 | 0 (0.00%) | 38.01 | +0.00 |
| Ranking convergence | ≥ 0.40 | 230 / 514 / 5 | 974 (43.35%) | 37.59 | -0.42 |
| Ranking convergence | ≥ 0.50 | 139 / 583 / 27 | 861 (38.32%) | 37.59 | -0.42 |
| Ranking convergence | ≥ 0.65 | 59 / 616 / 74 | 734 (32.67%) | 37.83 | -0.18 |
| Ranking convergence | ≥ 0.80 | 19 / 503 / 227 | 541 (24.08%) | 37.72 | -0.29 |
| Ranking convergence | ≥ 0.90 | 5 / 195 / 549 | 205 (9.12%) | 38.03 | +0.02 |
| Lexical information gain | ≤ 0.10 | 0 / 0 / 749 | 0 (0.00%) | 38.01 | +0.00 |
| Lexical information gain | ≤ 0.38 | 0 / 165 / 584 | 165 (7.34%) | 37.96 | -0.05 |
| Lexical information gain | ≤ 0.50 | 0 / 596 / 153 | 596 (26.52%) | 37.88 | -0.13 |
| Lexical information gain | ≤ 0.55 | 0 / 697 / 52 | 697 (31.02%) | 37.87 | -0.14 |
| Semantic novelty | ≤ 0.000 | 5 / 285 / 459 | 295 (13.13%) | **38.06** | **+0.05** |
| Semantic novelty | ≤ 0.025 | 14 / 299 / 436 | 327 (14.55%) | 38.04 | +0.03 |
| Semantic novelty | ≤ 0.050 | 48 / 344 / 357 | 440 (19.58%) | 37.99 | -0.02 |
| Semantic novelty | ≤ 0.075 | 138 / 366 / 245 | 642 (28.57%) | 37.85 | -0.16 |
| Semantic novelty | ≤ 0.100 | 266 / 327 / 156 | 859 (38.23%) | 37.80 | -0.21 |
| Semantic novelty | ≤ 0.125 | 368 / 299 / 82 | 1,035 (46.06%) | 37.76 | -0.25 |
| Semantic novelty | ≤ 0.150 | 461 / 250 / 38 | **1,172 (52.16%)** | 37.52 | -0.49 |

[Ranking sweep](snellius/bright_ranking_convergence/threshold_sweep.csv) · [Lexical sweep](snellius/bright_lexical_gain/threshold_sweep.csv) · [Semantic sweep](snellius/bright_semantic_novelty/threshold_sweep.csv)

![BRIGHT macro nDCG at 10 against mean expansion rounds for fixed budgets and all three replayed stopping rules](assets/bright_effectiveness_vs_expansion_rounds.png)

Each adaptive point uses a threshold replay on the local fixed-round trajectories. The diamonds mark fixed budgets of one, two, and three expansion rounds. [PDF](assets/bright_effectiveness_vs_expansion_rounds.pdf)

### Early-stopping formulas

#### Ranking convergence

Let $R_t$ be the set of document IDs in the top 10 results after round $t$, with $R_0$ taken from the original BM25 query. The Jaccard similarity between two consecutive rounds is

$$
J_t = \frac{|R_t \cap R_{t-1}|}{|R_t \cup R_{t-1}|}.
$$

The score measures top-10 membership overlap and ignores rank order within each set. If both sets are empty, the implementation sets $J_t=1$. The production run stops when $J_t \geq 0.80$.

#### Lexical information gain

Let $E_t$ be the set of unique analyzed terms from both expansion samples in round $t$. Let $H_{t-1}=V(q_0)\cup\bigcup_{i=1}^{t-1} E_i$ be the vocabulary from the original query and all previous expansions. The gain is the fraction of the current expansion's IDF weight contributed by new terms.

$$
G_t =
\frac{\displaystyle\sum_{w\in E_t\setminus H_{t-1}}\operatorname{IDF}(w)}
     {\displaystyle\sum_{w\in E_t}\operatorname{IDF}(w)}.
$$

The implementation uses the Lucene English analyzer and document frequencies from the split's BM25 index. If $N$ is the number of indexed documents with a contents field and $\operatorname{df}(w)$ is the number containing term $w$, then

$$
\operatorname{IDF}(w)=
\begin{cases}
\ln\!\left(1+\dfrac{N-\operatorname{df}(w)+0.5}{\operatorname{df}(w)+0.5}\right),
& \operatorname{df}(w)>0,\\
0, & \operatorname{df}(w)=0.
\end{cases}
$$

The implementation sets $G_t=0$ when the total IDF weight is zero. It stops when $G_t\leq\tau$, where $\tau=0.10$ in the completed runs.

#### Semantic novelty

Let $H_{t-1}=\bigcup_{i=0}^{t-1}R_i$ be the set of passage IDs from all earlier top-10 lists for the query, including BM25. Let $D_t=R_t\setminus H_{t-1}$ be the newly retrieved passage IDs and $E(d)$ the prebuilt Reason-Embed vector for passage $d$. For each new passage, the score measures its distance from the most similar passage already seen.

$$
N_t=\frac{1}{|D_t|}\sum_{d\in D_t}
\left(1-\max_{h\in H_{t-1}}\cos\!\big(E(d),E(h)\big)\right).
$$

The implementation sets $N_t=0$ when $D_t$ is empty. If there are new passages and the history is empty, the query continues. The replay in the results tables stops when $N_t\leq 0.050$.

All three rules check for an early stop after expansion rounds 1 and 2. A query that reaches round 3 stops at the cap. [Stopping implementation](./adathinkqe.py)

### Lexical information gain on BRIGHT

The gray curves show the seven split distributions. Each colored curve averages the seven split distributions equally at each gain value. Round 0 compares the original query against empty vocabulary history, giving a reference of 1.0 for every split. The dotted line marks the reported cutoff of 0.50.

![Aggregate BRIGHT lexical-gain distributions with gray split curves and colored round means](snellius/bright_lexical_gain/all_splits.png)

[Per-split plots and full threshold sweep](snellius/bright_lexical_gain/README.md)

### Ranking convergence on BRIGHT

This replay applies top-10 Jaccard stopping to the saved **ThinkQE (fixed 3 rounds), Qwen3.6-27B-FP8** rankings. Across the seven splits, mean similarity rose from **0.295** in round 1 to **0.801** in round 2 and **0.881** in round 3. Round 1 compares with BM25. Round 0 is a self-comparison reference at 1.0. The gray curves show individual splits, and each colored curve gives the equal-weight split mean for its round.

![Top-10 Jaccard across BRIGHT, with gray split curves and colored mean curves](snellius/bright_ranking_convergence/all_splits.png)

With two top-10 lists, sharing nine document IDs gives Jaccard $9/11=0.818$, so 0.80 allows one document to change. A threshold of 0.90 requires all ten IDs to match and is equivalent to 1.00 in this replay. These one-seed estimates use the same generation trajectories at every cutoff. The production ranking-convergence runs used a separately generated trajectory, which is why the replay work and scores differ from the production results above.

[Per-split plots and mean similarities](snellius/bright_ranking_convergence/README.md) · [Full threshold sweep by split](snellius/bright_ranking_convergence/threshold_sweep.csv)

### Semantic novelty on BRIGHT

The replay uses the fixed-three-round Qwen3.6-27B-FP8 trajectories and the published **Reason-Embed Qwen3 4B** passage vectors. For each newly retrieved top-10 passage, the score takes one minus its highest cosine similarity to that query's previous top-10 passages. The mean across newly retrieved passages is the stopping score. A round with no new passage IDs scores zero.

Mean novelty across splits fell from **0.138** in round 1 to **0.061** in round 2 and **0.031** in round 3. The gray curves show the individual splits and the colored curves weight each split equally. Round 0 is a zero-valued reference comparing the BM25 top 10 with itself. The dotted line marks the reported cutoff of 0.050.

![Semantic novelty distributions on BRIGHT with gray split curves and colored round means](snellius/bright_semantic_novelty/all_splits.png)

These are replay estimates on one seed. The 0.15 cutoff is the current default. At 0.05, the replay saved 19.58% of expansion rounds with a 0.02-point drop in mean nDCG@10.

[Per-split plots and mean scores](snellius/bright_semantic_novelty/README.md) · [Full threshold sweep by split](snellius/bright_semantic_novelty/threshold_sweep.csv)

### Evaluation and sources

Per-query scores come from `trec_eval -c -q -m ndcg_cut.10` using the working-tree BRIGHT qrels. The inputs are `bm25-aug0_result_retrieval.trec` and `final_result_retrieval.trec` in the ranking-convergence runs and `bm25-aug3_result_retrieval.trec` in the fixed-round runs. The evaluator reproduced every saved domain mean. For scores or stopping rounds $x_i$, population variance is $\sum_i (x_i - \bar{x})^2/n$, and standard deviation is its square root. Here $n$ counts queries in the domain or pooled rows and domains in the macro row. Production stopping rounds come from `adaptive_summary.json`. Replay scores and stopping rounds come from the linked threshold sweeps and the saved per-query round scores. The Psychology run reused saved generations after a Lucene clause-limit failure. [AdaThinkQE outputs](/scratch-shared/araudvee/thinkqe/outputs) · [Fixed-round ThinkQE outputs](/scratch-shared/scur0920/thinkqe/outputs)

The semantic-novelty and lexical-gain table entries are full-domain replays. The earlier smoke jobs were exploratory.

## Retrieval dynamics and query difficulty

The final analyses supporting the report are available in
[retrieval_behavior_analysis](../retrieval_behavior_analysis/README.md).

- [TREC DL19 and DL20 retrieval dynamics](../retrieval_behavior_analysis/retrieval_dynamics_comp/README.md)
- [BRIGHT retrieval dynamics](../retrieval_behavior_analysis/retrieval_dynamics_bright/README.md)
- [Query difficulty and expansion dynamics](../retrieval_behavior_analysis/query_difficulty_analysis/README.md)
- [Accumulation ablation on DL19 and DL20](../retrieval_behavior_analysis/retrieval_dynamics_comp/extensions/accumulation_ablation/README.md)

These READMEs contain the final results, methodology,
statistical analyses, figures and reproducibility instructions.

## Scratch run metrics and artifact index

The inventory counts the runs included in this report. The detailed tables use saved aggregate JSON and per-round summaries. A dash indicates a metric or artifact that was unavailable or does not apply. If the evaluator adds recall measures to an existing ranking, the table states that provenance. Paths are on Snellius. Large per-query and ranking artifacts are indexed by their source paths.

| Output root | Run directories | Empty | Permission denied | Retrieval metric JSONs | Answer metric JSONs |
| --- | --- | --- | --- | --- | --- |
| [scur0900](/scratch-shared/scur0900/thinkqe/outputs) | 460 | 382 | 0 | 244 | 0 |
| [scur0920](/scratch-shared/scur0920/thinkqe/outputs) | 17 | 0 | 1 | 70 | 44 |
| [araudvee](/scratch-shared/araudvee/thinkqe/outputs) | 18 | 0 | 0 | 49 | 0 |

**Final round cross-check from surviving metric JSONs**

| Backbone | Benchmark | R3 run files | nDCG@10 | MAP | R@1k |
| --- | --- | --- | --- | --- | --- |
| Qwen3.6 API | DL19 | 1 | 67.36 | 46.00 | 88.95 |
| Qwen3.6 API | DL20 | 1 | 67.66 | 46.07 | 88.67 |
| Qwen3.6 API | BRIGHT macro-average | 7 | 37.82 | — | — |
| Qwen3-8B | DL19 | 3 | 64.67 | 44.33 | 87.79 |
| Qwen3-8B | DL20 | 3 | 63.23 | 41.85 | 88.44 |
| Qwen3-8B | BRIGHT macro-average | 21 | 34.87 | — | — |
| Qwen3.8-27B | DL19 | 3 | 66.58 | 45.70 | 88.36 |
| Qwen3.8-27B | DL20 | 3 | 66.87 | 46.27 | 87.90 |
| R1-Distill-Qwen-14B | BRIGHT macro-average | 21 | 34.66 | — | — |

### Local reproduction and Qwen3.8-27B on scur0900

The following inventory counts run folders and aggregate JSON files. The baseline folder is indexed separately. Results in the reproduction tables above remain available for variants whose metric files are absent. The Qwen3.8-27B DL19 scratch mean for R@1k is 88.36, compared with 88.3 in the draft table. For BRIGHT Qwen3.8-27B, round 0 survives for all seven domains and rounds 1 and 2 survive for psychology. Round-3 metrics were unavailable.

| Backbone | Run tag without seed | Run directories | Empty directories | Metric JSON files | R3 metric files |
| --- | --- | --- | --- | --- | --- |
| DeepSeek-R1-Distill-Qwen-1.5B | batched | 1 | 1 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-1.5B | untagged | 1 | 1 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | batched | 27 | 6 | 84 | 21 |
| DeepSeek-R1-Distill-Qwen-14B | lam1_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | lam2_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | lam4_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | lam5_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | lam6_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | noaccum_batched | 21 | 20 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | noboth_batched | 21 | 19 | 1 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | nofilter_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | nothink1r_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | par1_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | par3_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | par4_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | par5_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | par6_batched | 21 | 21 | 0 | 0 |
| DeepSeek-R1-Distill-Qwen-14B | untagged | 1 | 1 | 0 | 0 |
| OpenThinker2-7B | batched | 27 | 27 | 0 | 0 |
| Phi-4-reasoning | batched | 1 | 1 | 0 | 0 |
| Phi-4-reasoning | thinksplit_batched | 27 | 27 | 0 | 0 |
| Qwen3-14B | batched | 27 | 27 | 0 | 0 |
| Qwen3-8B | batched | 27 | 0 | 108 | 27 |
| Qwen3.8-27B | batched | 27 | 0 | 51 | 6 |
| **Total** |  | 460 | 382 | 244 | 54 |

<details>
<summary>BRIGHT nDCG@10 by domain, seed and round (64 runs)</summary>

| Domain | Backbone | Run tag | R0 | R1 | R2 | R3 |
| --- | --- | --- | --- | --- | --- | --- |
| biology | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 18.24 | 42.22 | 45.63 | 45.66 |
| biology | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 18.24 | 41.65 | 46.06 | 46.32 |
| biology | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 18.24 | 43.86 | 47.45 | 47.32 |
| biology | DeepSeek-R1-Distill-Qwen-14B | [noboth_batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__noboth_batched_s0) | 18.24 | — | — | — |
| biology | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s0) | 18.24 | 43.59 | 46.67 | 48.16 |
| biology | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s1) | 18.24 | 44.86 | 48.24 | 48.31 |
| biology | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s2) | 18.24 | 44.91 | 49.30 | 49.55 |
| biology | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s0) | 18.24 | — | — | — |
| biology | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s1) | 18.24 | — | — | — |
| biology | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s2) | 18.24 | — | — | — |
| earth_science | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 27.91 | 50.75 | 52.30 | 52.80 |
| earth_science | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 27.91 | 48.14 | 51.24 | 50.58 |
| earth_science | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 27.91 | 49.91 | 51.30 | 51.60 |
| earth_science | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s0) | 27.91 | 52.72 | 54.56 | 53.95 |
| earth_science | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s1) | 27.91 | 52.57 | 54.11 | 54.47 |
| earth_science | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s2) | 27.91 | 52.14 | 54.33 | 54.22 |
| earth_science | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s0) | 27.91 | — | — | — |
| earth_science | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s1) | 27.91 | — | — | — |
| earth_science | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s2) | 27.91 | — | — | — |
| economics | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 16.45 | 25.76 | 28.32 | 27.86 |
| economics | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 16.45 | 26.23 | 27.92 | 28.69 |
| economics | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 16.45 | 25.49 | 27.78 | 28.78 |
| economics | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s0) | 16.45 | 25.93 | 27.30 | 27.57 |
| economics | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s1) | 16.45 | 24.80 | 25.57 | 26.00 |
| economics | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s2) | 16.45 | 26.53 | 27.97 | 27.54 |
| economics | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s0) | 16.45 | — | — | — |
| economics | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s1) | 16.45 | — | — | — |
| economics | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s2) | 16.45 | — | — | — |
| psychology | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 13.42 | 32.90 | 36.09 | 37.31 |
| psychology | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 13.42 | 33.41 | 38.28 | 39.44 |
| psychology | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 13.42 | 33.90 | 38.64 | 39.24 |
| psychology | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s0) | 13.42 | 33.26 | 36.53 | 36.47 |
| psychology | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s1) | 13.42 | 33.56 | 35.64 | 35.74 |
| psychology | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s2) | 13.42 | 34.37 | 36.52 | 36.67 |
| psychology | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s0) | 13.42 | 33.92 | 35.92 | — |
| psychology | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s1) | 13.42 | 33.76 | 35.59 | — |
| psychology | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s2) | 13.42 | 32.76 | 35.55 | — |
| robotics | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 10.91 | 19.29 | 22.16 | 22.06 |
| robotics | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 10.91 | 17.43 | 19.69 | 20.05 |
| robotics | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 10.91 | 19.57 | 21.33 | 20.27 |
| robotics | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s0) | 10.91 | 19.50 | 20.24 | 19.73 |
| robotics | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s1) | 10.91 | 18.45 | 19.38 | 20.97 |
| robotics | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s2) | 10.91 | 18.43 | 19.53 | 20.12 |
| robotics | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s0) | 10.91 | — | — | — |
| robotics | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s1) | 10.91 | — | — | — |
| robotics | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s2) | 10.91 | — | — | — |
| stackoverflow | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 16.26 | 26.10 | 29.03 | 28.78 |
| stackoverflow | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 16.26 | 28.41 | 29.55 | 29.36 |
| stackoverflow | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 16.26 | 26.41 | 27.59 | 27.28 |
| stackoverflow | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s0) | 16.26 | 27.97 | 28.90 | 28.50 |
| stackoverflow | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s1) | 16.26 | 28.41 | 29.18 | 29.10 |
| stackoverflow | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s2) | 16.26 | 28.50 | 28.35 | 28.70 |
| stackoverflow | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s0) | 16.26 | — | — | — |
| stackoverflow | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s1) | 16.26 | — | — | — |
| stackoverflow | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s2) | 16.26 | — | — | — |
| sustainable_living | DeepSeek-R1-Distill-Qwen-14B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 16.13 | 27.02 | 27.39 | 28.15 |
| sustainable_living | DeepSeek-R1-Distill-Qwen-14B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 16.13 | 25.74 | 27.30 | 28.17 |
| sustainable_living | DeepSeek-R1-Distill-Qwen-14B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 16.13 | 25.10 | 27.27 | 28.10 |
| sustainable_living | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s0) | 16.13 | 27.66 | 29.02 | 28.90 |
| sustainable_living | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s1) | 16.13 | 28.16 | 27.95 | 28.99 |
| sustainable_living | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s2) | 16.13 | 27.97 | 28.60 | 28.68 |
| sustainable_living | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s0) | 16.13 | — | — | — |
| sustainable_living | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s1) | 16.13 | — | — | — |
| sustainable_living | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s2) | 16.13 | — | — | — |

</details>

<details>
<summary>TREC DL per-seed results (48 round rows)</summary>

| Dataset | Backbone | Run tag | Round | nDCG@10 | MAP | R@1 | R@5 | R@10 | R@20 | R@100 | R@1k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DL19 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s0) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s0) | 1 | 63.77 | 43.02 | 4.14 | 15.33 | 24.72 | 37.11 | 60.45 | 86.23 |
| DL19 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s0) | 2 | 63.78 | 44.26 | 4.74 | 16.01 | 23.39 | 36.89 | 60.33 | 87.82 |
| DL19 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s0) | 3 | 64.13 | 44.38 | 4.66 | 16.03 | 24.50 | 37.49 | 59.98 | 87.61 |
| DL19 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s1) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s1) | 1 | 64.21 | 43.40 | 4.18 | 15.43 | 24.13 | 36.92 | 60.57 | 88.42 |
| DL19 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s1) | 2 | 65.05 | 44.33 | 5.12 | 14.88 | 24.14 | 36.72 | 60.21 | 88.62 |
| DL19 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s1) | 3 | 64.71 | 44.57 | 5.00 | 15.01 | 24.11 | 37.15 | 60.17 | 88.46 |
| DL19 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s2) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s2) | 1 | 63.00 | 41.96 | 4.14 | 14.51 | 23.14 | 35.12 | 58.25 | 86.54 |
| DL19 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s2) | 2 | 64.85 | 43.33 | 4.06 | 14.73 | 24.50 | 35.30 | 59.87 | 87.01 |
| DL19 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s2) | 3 | 65.17 | 44.04 | 3.96 | 15.82 | 25.35 | 36.12 | 60.23 | 87.31 |
| DL19 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s0) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s0) | 1 | 66.61 | 43.80 | 4.28 | 14.25 | 24.14 | 36.35 | 60.69 | 86.71 |
| DL19 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s0) | 2 | 67.41 | 45.44 | 4.35 | 16.74 | 25.04 | 37.22 | 60.92 | 87.79 |
| DL19 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s0) | 3 | 68.33 | 46.36 | 5.13 | 16.81 | 25.76 | 37.49 | 61.33 | 88.02 |
| DL19 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s1) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s1) | 1 | 65.12 | 45.19 | 4.68 | 16.17 | 25.03 | 36.98 | 61.56 | 88.92 |
| DL19 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s1) | 2 | 65.71 | 45.85 | 5.07 | 15.90 | 24.68 | 37.19 | 62.13 | 88.64 |
| DL19 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s1) | 3 | 64.72 | 45.40 | 5.07 | 15.72 | 24.03 | 37.45 | 61.67 | 88.60 |
| DL19 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s2) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 |
| DL19 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s2) | 1 | 65.61 | 43.89 | 4.04 | 15.42 | 23.41 | 34.64 | 60.71 | 87.09 |
| DL19 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s2) | 2 | 66.02 | 44.89 | 3.96 | 16.54 | 24.15 | 36.71 | 61.69 | 87.51 |
| DL19 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s2) | 3 | 66.70 | 45.34 | 4.81 | 16.00 | 24.38 | 36.71 | 61.99 | 88.45 |
| DL20 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s0) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s0) | 1 | 61.94 | 40.06 | 4.83 | 20.57 | 33.05 | 44.01 | 69.63 | 87.93 |
| DL20 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s0) | 2 | 62.14 | 41.62 | 4.64 | 21.93 | 32.41 | 44.16 | 70.16 | 88.62 |
| DL20 | Qwen3-8B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s0) | 3 | 62.44 | 41.14 | 4.71 | 21.23 | 32.94 | 44.16 | 70.66 | 88.69 |
| DL20 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s1) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s1) | 1 | 61.33 | 40.49 | 5.01 | 19.90 | 32.46 | 44.58 | 71.36 | 88.52 |
| DL20 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s1) | 2 | 62.12 | 41.43 | 4.31 | 20.04 | 32.25 | 44.16 | 71.19 | 88.53 |
| DL20 | Qwen3-8B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s1) | 3 | 62.99 | 42.07 | 4.48 | 21.87 | 32.83 | 44.00 | 71.26 | 88.27 |
| DL20 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s2) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s2) | 1 | 62.23 | 40.94 | 5.47 | 20.52 | 32.59 | 44.10 | 68.87 | 87.89 |
| DL20 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s2) | 2 | 62.74 | 41.64 | 4.53 | 22.13 | 33.06 | 44.84 | 70.73 | 88.20 |
| DL20 | Qwen3-8B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s2) | 3 | 64.25 | 42.34 | 5.36 | 21.68 | 33.65 | 44.65 | 71.13 | 88.35 |
| DL20 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s0) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s0) | 1 | 64.98 | 43.42 | 5.98 | 21.89 | 34.05 | 45.55 | 71.04 | 88.51 |
| DL20 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s0) | 2 | 66.43 | 45.34 | 6.55 | 23.12 | 35.06 | 46.55 | 72.00 | 88.50 |
| DL20 | Qwen3.8-27B | [batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s0) | 3 | 67.00 | 46.09 | 6.42 | 23.66 | 34.87 | 46.68 | 71.69 | 88.10 |
| DL20 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s1) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s1) | 1 | 65.25 | 44.74 | 5.95 | 22.67 | 35.07 | 46.60 | 71.55 | 87.72 |
| DL20 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s1) | 2 | 67.12 | 46.69 | 6.46 | 24.89 | 36.50 | 46.90 | 71.43 | 88.42 |
| DL20 | Qwen3.8-27B | [batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s1) | 3 | 67.04 | 46.50 | 6.37 | 25.48 | 36.67 | 45.86 | 71.88 | 88.28 |
| DL20 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s2) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 |
| DL20 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s2) | 1 | 64.81 | 44.28 | 6.09 | 22.17 | 35.31 | 47.06 | 71.42 | 87.96 |
| DL20 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s2) | 2 | 66.75 | 45.92 | 6.17 | 23.25 | 36.39 | 47.42 | 71.65 | 88.07 |
| DL20 | Qwen3.8-27B | [batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s2) | 3 | 66.56 | 46.21 | 6.16 | 24.87 | 36.06 | 47.26 | 71.97 | 87.31 |

</details>

<details>
<summary>Supplementary retrieval metrics from surviving scur0900 rankings, including RM3 biology</summary>

Original nDCG@10 is used where present. Other cells were re-scored with jtreceval and the shared scur0900 BRIGHT judgments.

| Ranking (relative to scur0900 outputs) | nDCG@10 | R@1 | R@5 | R@10 | R@20 | R@100 | R@1k |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [baselines/rm3/biology.trec](/scratch-shared/scur0900/thinkqe/outputs/baselines/rm3/biology.trec) | 15.99 | 4.90 | 14.41 | 19.41 | 23.31 | 38.06 | 70.01 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug0_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug0_result_retrieval.trec) | 18.24 | 5.38 | 16.40 | 22.39 | 26.96 | 42.05 | 76.44 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug1_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug1_result_retrieval.trec) | 42.22 | 15.60 | 37.92 | 45.28 | 56.16 | 75.13 | 92.37 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug2_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug2_result_retrieval.trec) | 45.63 | 16.57 | 41.01 | 48.18 | 57.93 | 76.85 | 95.36 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug3_result_retrieval.trec) | 45.66 | 16.73 | 41.96 | 47.98 | 58.58 | 77.52 | 95.04 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s1/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s1/bm25-aug3_result_retrieval.trec) | 46.32 | 17.06 | 41.00 | 49.37 | 59.59 | 76.13 | 94.56 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s2/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s2/bm25-aug3_result_retrieval.trec) | 47.32 | 17.86 | 42.74 | 50.60 | 59.77 | 78.62 | 94.84 |
| [biology_DeepSeek-R1-Distill-Qwen-14B__noaccum_batched_s1/bm25-aug0_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__noaccum_batched_s1/bm25-aug0_result_retrieval.trec) | 18.24 | 5.38 | 16.40 | 22.39 | 26.96 | 42.05 | 76.44 |
| [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s0/bm25-aug3_result_retrieval.trec) | 52.80 | 22.83 | 44.37 | 53.17 | 60.89 | 77.60 | 91.25 |
| [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s1/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s1/bm25-aug3_result_retrieval.trec) | 50.58 | 22.73 | 41.47 | 51.02 | 59.48 | 76.64 | 91.65 |
| [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s2/bm25-aug3_result_retrieval.trec](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s2/bm25-aug3_result_retrieval.trec) | 51.60 | 22.38 | 42.83 | 52.19 | 59.87 | 77.45 | 91.49 |

</details>

### Qwen3.6 API and auxiliary retrieval runs on scur0920

<details>
<summary>TREC DL and BRIGHT round-level retrieval metrics</summary>

The table also includes the Qwen3.6 DL19 smoke run and the DeepSeek-R1-Distill-Qwen-1.5B trajectory-log run. Previously unreported recall cutoffs were re-scored from the saved BRIGHT rankings using the matching working-tree judgments. The last column names those cutoffs.

| Run | Round | nDCG@10 | MAP | R@1 | R@5 | R@10 | R@20 | R@100 | R@1k | Re-scored cutoffs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0) | 0 | 18.45 | — | 5.17 | 16.35 | 22.35 | 26.98 | 42.09 | 76.58 | R@1, R@1000, R@20 |
| [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0) | 1 | 56.14 | — | 21.06 | 47.56 | 59.17 | 66.85 | 83.05 | 96.52 | R@1, R@1000, R@20 |
| [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0) | 2 | 57.17 | — | 21.87 | 49.14 | 59.78 | 66.74 | 82.92 | 96.68 | R@1, R@1000, R@20 |
| [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0) | 3 | 56.69 | — | 21.63 | 48.78 | 60.02 | 66.53 | 81.90 | 96.19 | R@1, R@1000, R@20 |
| [dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 | — |
| [dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0) | 1 | 53.11 | 35.86 | 2.29 | 12.39 | 20.29 | 30.67 | 54.69 | 80.08 | — |
| [dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0) | 2 | 57.20 | 38.00 | 2.87 | 13.48 | 22.12 | 31.94 | 55.49 | 82.06 | — |
| [dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0) | 3 | 57.92 | 39.22 | 3.11 | 14.04 | 23.03 | 32.07 | 55.98 | 82.87 | — |
| [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0) | 0 | 50.58 | 30.13 | 3.61 | 11.37 | 17.51 | 26.98 | 49.10 | 75.01 | — |
| [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0) | 1 | 65.91 | 44.51 | 4.94 | 15.54 | 23.58 | 38.13 | 63.18 | 88.71 | — |
| [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0) | 2 | 66.93 | 45.70 | 5.14 | 15.54 | 24.55 | 38.10 | 63.00 | 89.06 | — |
| [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0) | 3 | 67.36 | 46.00 | 5.14 | 16.16 | 25.01 | 38.04 | 62.57 | 88.95 | — |
| [dl19_Qwen3.6__smoke5r1_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__smoke5r1_s0) | 0 | 7.20 | 3.61 | 0.43 | 1.39 | 2.43 | 3.78 | 6.23 | 10.16 | — |
| [dl19_Qwen3.6__smoke5r1_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__smoke5r1_s0) | 1 | 8.04 | 4.42 | 0.50 | 1.92 | 3.10 | 3.75 | 6.65 | 10.40 | — |
| [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0) | 0 | 47.96 | 28.56 | 4.27 | 15.80 | 24.67 | 32.55 | 55.99 | 78.63 | — |
| [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0) | 1 | 66.81 | 45.18 | 6.15 | 23.72 | 35.64 | 46.64 | 72.39 | 88.24 | — |
| [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0) | 2 | 66.51 | 45.24 | 6.04 | 24.27 | 34.53 | 45.95 | 72.62 | 88.49 | — |
| [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0) | 3 | 67.66 | 46.07 | 6.47 | 25.16 | 34.99 | 46.44 | 71.66 | 88.67 | — |
| [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0) | 0 | 28.45 | — | 10.04 | 24.72 | 32.91 | 43.24 | 59.95 | 81.12 | R@1, R@1000, R@20 |
| [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0) | 1 | 57.90 | — | 23.89 | 49.09 | 59.71 | 69.04 | 80.09 | 93.32 | R@1, R@1000, R@20 |
| [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0) | 2 | 57.81 | — | 24.59 | 48.77 | 59.14 | 67.71 | 79.16 | 92.36 | R@1, R@1000, R@20 |
| [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0) | 3 | 58.05 | — | 24.45 | 48.50 | 59.31 | 66.98 | 79.49 | 92.22 | R@1, R@1000, R@20 |
| [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0) | 0 | 16.45 | — | 5.43 | 10.80 | 17.72 | 24.58 | 40.77 | 68.33 | R@1, R@1000, R@20 |
| [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0) | 1 | 28.95 | — | 10.61 | 23.42 | 31.49 | 38.59 | 58.48 | 83.01 | R@1, R@1000, R@20 |
| [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0) | 2 | 28.73 | — | 8.95 | 22.20 | 33.17 | 38.00 | 57.09 | 84.80 | R@1, R@1000, R@20 |
| [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0) | 3 | 29.19 | — | 10.25 | 23.69 | 32.33 | 39.33 | 58.20 | 83.80 | R@1, R@1000, R@20 |
| [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0) | 0 | 13.42 | — | 4.58 | 11.06 | 15.84 | 20.48 | 37.69 | 62.12 | R@1, R@1000, R@20 |
| [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0) | 1 | 38.08 | — | 13.04 | 37.11 | 46.61 | 52.73 | 69.62 | 87.07 | R@1, R@1000, R@20 |
| [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0) | 2 | 39.36 | — | 15.08 | 36.19 | 46.45 | 52.10 | 69.42 | 87.88 | R@1, R@1000, R@20 |
| [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0) | 3 | 38.43 | — | 13.11 | 35.63 | 45.69 | 51.25 | 71.47 | 86.64 | R@1, R@1000, R@20 |
| [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0) | 0 | 10.91 | — | 3.19 | 10.35 | 14.55 | 20.05 | 37.11 | 65.82 | R@1, R@1000, R@20 |
| [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0) | 1 | 21.12 | — | 7.68 | 20.55 | 24.15 | 31.46 | 52.85 | 86.50 | R@1, R@1000, R@20 |
| [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0) | 2 | 22.77 | — | 8.46 | 22.30 | 25.38 | 32.81 | 53.45 | 85.38 | R@1, R@1000, R@20 |
| [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0) | 3 | 23.59 | — | 9.04 | 21.12 | 27.46 | 32.45 | 56.46 | 86.20 | R@1, R@1000, R@20 |
| [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0) | 0 | 16.60 | — | 5.05 | 14.34 | 19.83 | 26.79 | 41.00 | 67.42 | R@1, R@1000, R@20 |
| [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0) | 1 | 29.16 | — | 8.34 | 23.20 | 33.90 | 43.43 | 63.87 | 85.81 | R@1, R@1000, R@20 |
| [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0) | 2 | 30.12 | — | 9.30 | 24.10 | 33.78 | 42.47 | 63.73 | 86.17 | R@1, R@1000, R@20 |
| [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0) | 3 | 30.40 | — | 9.30 | 24.35 | 34.01 | 44.89 | 62.31 | 85.95 | R@1, R@1000, R@20 |
| [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0) | 0 | 16.13 | — | 6.33 | 12.73 | 20.71 | 25.77 | 42.00 | 74.24 | R@1, R@1000, R@20 |
| [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0) | 1 | 27.36 | — | 8.46 | 26.67 | 34.78 | 45.60 | 65.20 | 86.15 | R@1, R@1000, R@20 |
| [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0) | 2 | 28.61 | — | 8.37 | 27.81 | 35.37 | 46.39 | 64.84 | 86.82 | R@1, R@1000, R@20 |
| [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0) | 3 | 28.40 | — | 8.47 | 27.33 | 35.52 | 46.99 | 65.04 | 86.41 | R@1, R@1000, R@20 |

</details>

<details>
<summary>BrowseComp-Plus retrieval including the 20-query smoke test</summary>

| Run | Qrels | Round | nDCG@10 | R@5 | R@10 | R@100 | R@1k |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Evidence | 0 | 1.63 | 1.18 | 1.73 | 4.66 | 13.65 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Gold | 0 | 1.66 | 1.39 | 2.06 | 6.10 | 17.28 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Evidence | 1 | 1.80 | 1.31 | 1.68 | 4.56 | 13.09 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Gold | 1 | 1.96 | 2.10 | 2.58 | 6.68 | 17.74 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Evidence | 2 | 1.91 | 1.38 | 1.78 | 4.62 | 12.28 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Gold | 2 | 2.23 | 2.14 | 2.82 | 6.78 | 16.05 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Evidence | 3 | 2.05 | 1.50 | 1.93 | 4.99 | 12.17 |
| [830-query production](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | Gold | 3 | 2.48 | 2.53 | 3.13 | 6.99 | 16.05 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Evidence | 0 | 0.04 | 0.01 | 0.03 | 0.03 | 0.19 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Gold | 0 | 0.05 | 0.01 | 0.05 | 0.05 | 0.22 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Evidence | 1 | 0.04 | 0.03 | 0.03 | 0.03 | 0.19 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Gold | 1 | 0.05 | 0.05 | 0.05 | 0.05 | 0.29 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Evidence | 2 | 0.05 | 0.03 | 0.03 | 0.03 | 0.20 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Gold | 2 | 0.06 | 0.05 | 0.05 | 0.05 | 0.29 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Evidence | 3 | 0.04 | 0.03 | 0.03 | 0.03 | 0.19 |
| [20-query smoke](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | Gold | 3 | 0.05 | 0.05 | 0.05 | 0.05 | 0.23 |

</details>

### AdaThinkQE production and pilots on araudvee

The table lists 18 production and pilot directories, of which 9 have final metrics. The other folders retain partial outputs or configuration. Job IDs come from each run configuration and identify the initial or recorded job. The final metric uses the ranking at each query’s chosen stopping round.

<details>
<summary>All adaptive run attempts, intermediate rounds and stopping counts</summary>

| Domain | Backbone | Run tag | Job | Status | Threshold | Cap | R0 | R1 | R2 | R3 | Final nDCG@10 | Queries with stops | Stops R1 / R2 / R3 | Mean rounds | Total rounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| biology | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051961 | Final | 0.80 | 3 | 18.45 | 55.79 | 56.36 | 56.40 | 56.40 | 103 | 3 / 66 / 34 | 2.3010 | 237 |
| biology | Qwen3.6-27B-FP8 | [ada-ranking-convergence_qwen36-smoke_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6-27B-FP8__ada-ranking-convergence_qwen36-smoke_batched_s0) | 30050563 | Partial | — | — | — | — | — | — | — | — | — | — | — |
| biology | Qwen3.6 | [ada-ranking-convergence_j080-r3-serial_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_j080-r3-serial_s0) | 29904538 | Partial | — | — | 18.45 | — | — | — | — | — | — | — | — |
| biology | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978096 | Partial | — | — | 18.45 | — | — | — | — | — | — | — | — |
| biology | Qwen3.6 | [ada-ranking-convergence_smoke_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_smoke_s0) | — | Final | 0.00 | 3 | 0.00 | 36.60 | — | — | 36.60 | 2 | 2 / 0 / 0 | 1.0000 | 2 |
| biology | Qwen3.6 | [ada-semantic-novelty_smoke-gpu_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-semantic-novelty_smoke-gpu_s0) | 29895086 | Final | 2.00 | 3 | 0.00 | 32.11 | — | — | 32.11 | 2 | 2 / 0 / 0 | 1.0000 | 2 |
| earth_science | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/earth_science_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051962 | Final | 0.80 | 3 | 28.45 | 58.11 | 58.99 | 58.60 | 58.60 | 116 | 1 / 83 / 32 | 2.2672 | 263 |
| earth_science | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/earth_science_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978097 | Partial | — | — | 28.45 | — | — | — | — | — | — | — | — |
| economics | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/economics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051963 | Final | 0.80 | 3 | 16.45 | 28.73 | 29.25 | 29.40 | 29.40 | 103 | 4 / 69 / 30 | 2.2524 | 232 |
| economics | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/economics_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978099 | Partial | — | — | 16.45 | — | — | — | — | — | — | — | — |
| psychology | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/psychology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051964 | Final | 0.80 | 3 | 13.42 | 39.23 | 39.63 | 40.97 | 40.97 | 101 | 1 / 72 / 28 | 2.2673 | 229 |
| psychology | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/psychology_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978100 | Partial | — | — | 13.42 | — | — | — | — | — | — | — | — |
| robotics | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/robotics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051965 | Final | 0.80 | 3 | 10.91 | 21.06 | 22.40 | 22.57 | 22.57 | 101 | 5 / 58 / 38 | 2.3267 | 235 |
| robotics | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/robotics_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978101 | Partial | — | — | 10.91 | — | — | — | — | — | — | — | — |
| stackoverflow | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/stackoverflow_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051966 | Final | 0.80 | 3 | 16.60 | 31.13 | 32.46 | 33.08 | 33.08 | 117 | 6 / 60 / 51 | 2.3846 | 279 |
| stackoverflow | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/stackoverflow_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978102 | Partial | — | — | 16.60 | — | — | — | — | — | — | — | — |
| sustainable_living | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/sustainable_living_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 30051967 | Final | 0.80 | 3 | 16.13 | 28.06 | 28.97 | 28.81 | 28.81 | 108 | 4 / 73 / 31 | 2.2500 | 243 |
| sustainable_living | Qwen3.6 | [ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/sustainable_living_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 29978103 | Partial | — | — | 16.13 | — | — | — | — | — | — | — | — |

</details>

<details>
<summary>Final adaptive recall from saved rankings</summary>

These cutoffs were re-scored with jtreceval against the full BRIGHT domain judgments using the complete-query option. The table uses the seven completed ranking-convergence runs with a three-round cap. Smoke metrics in the preceding table use their original query subsets.

| Domain | Backbone | Run tag | R@1 | R@5 | R@10 | R@20 | R@100 | R@1k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| biology | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 21.79 | 50.25 | 58.12 | 66.85 | 80.41 | 96.68 |
| earth_science | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/earth_science_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 25.28 | 48.13 | 59.18 | 68.67 | 80.13 | 93.01 |
| economics | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/economics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 9.25 | 24.68 | 32.24 | 40.11 | 57.07 | 84.48 |
| psychology | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/psychology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 14.31 | 37.26 | 46.96 | 54.20 | 69.94 | 88.34 |
| robotics | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/robotics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 7.25 | 21.79 | 27.50 | 35.76 | 53.42 | 84.85 |
| stackoverflow | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/stackoverflow_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 11.01 | 25.98 | 38.44 | 44.52 | 63.02 | 86.37 |
| sustainable_living | Qwen3.6-27B-FP8 | [ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/sustainable_living_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 9.50 | 28.17 | 35.85 | 43.57 | 64.86 | 86.29 |

</details>

<details>
<summary>CoverageBench retrieval with graded nDCG and all released reference rows</summary>

Metrics are on the 0–100 scale. The released reference rows are printed to one decimal point on that scale in the source file.

| Dataset | Round or baseline | Source | nDCG@10 | nDCG@20 | Graded nDCG@20 | α-nDCG@20 | StRec@20 | R@100 | Topics |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | round 0 (BM25) | Saved JSON | 46.07 | 42.59 | 25.09 | 34.81 | 60.30 | 15.53 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | round 1 | Saved JSON | 66.48 | 64.38 | 40.87 | 47.05 | 67.09 | 21.44 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | round 2 | Saved JSON | 66.91 | 63.24 | 39.98 | 46.06 | 67.86 | 21.20 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | round 3 | Saved JSON | 67.23 | 63.18 | 40.07 | 45.64 | 67.06 | 21.32 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_bm25 | Released run | 52.10 | 47.50 | 27.10 | 35.70 | 57.70 | 19.00 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_qwen3 | Released run | 74.50 | 70.00 | 41.20 | 43.70 | 59.70 | 28.70 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_bm25 | Released run | 62.20 | 58.10 | 34.30 | 41.90 | 63.30 | 10.60 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_bm25_qwen3 | Released run | 40.70 | 41.00 | 25.00 | 33.10 | 56.40 | 10.60 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_qwen3 | Released run | 72.60 | 70.00 | 42.10 | 42.70 | 61.90 | 16.20 | 25/25 |
| [cast2020](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_qwen3_qwen3 | Released run | 73.30 | 70.40 | 41.00 | 43.60 | 60.30 | 16.20 | 25/25 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | round 0 (BM25) | Saved JSON | 52.98 | 44.80 | 38.08 | 47.59 | 65.93 | 48.02 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | round 1 | Saved JSON | 68.32 | 61.63 | 54.11 | 61.23 | 76.44 | 67.48 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | round 2 | Saved JSON | 66.97 | 60.61 | 53.49 | 60.21 | 74.70 | 64.96 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | round 3 | Saved JSON | 67.57 | 60.79 | 53.71 | 60.11 | 74.45 | 64.92 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_bm25 | Released run | 53.00 | 44.80 | 38.10 | 47.60 | 65.90 | 48.00 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_qwen3 | Released run | 77.90 | 70.10 | 60.50 | 65.20 | 81.40 | 74.60 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_bm25 | Released run | 72.20 | 61.00 | 53.20 | 61.60 | 73.20 | 41.10 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_bm25_qwen3 | Released run | 64.00 | 52.40 | 46.00 | 55.40 | 69.60 | 41.10 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_qwen3 | Released run | 81.20 | 75.40 | 64.70 | 67.60 | 83.80 | 65.10 | 50/50 |
| [crux_duc04](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_qwen3_qwen3 | Released run | 78.70 | 71.30 | 62.20 | 66.30 | 82.60 | 65.10 | 50/50 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | round 0 (BM25) | Saved JSON | 41.22 | 42.93 | 41.25 | 46.92 | 63.39 | 58.61 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | round 1 | Saved JSON | 52.78 | 55.62 | 54.33 | 57.76 | 72.93 | 74.78 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | round 2 | Saved JSON | 53.73 | 56.40 | 55.61 | 59.29 | 74.50 | 76.21 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | round 3 | Saved JSON | 54.00 | 56.93 | 55.85 | 59.58 | 74.43 | 76.73 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_bm25 | Released run | 41.20 | 42.90 | 41.30 | 46.90 | 63.40 | 58.60 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | initial_qwen3 | Released run | 57.70 | 61.00 | 61.10 | 64.80 | 81.30 | 79.30 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_bm25 | Released run | 53.50 | 53.30 | 52.10 | 57.00 | 71.00 | 52.80 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_bm25_qwen3 | Released run | 48.90 | 49.30 | 49.00 | 55.10 | 68.90 | 52.80 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | rank1_qwen3 | Released run | 57.90 | 61.60 | 59.70 | 61.30 | 83.10 | 73.50 | 100/100 |
| [crux_multinews](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/coverage_per_round.txt) | rerank_qwen3_qwen3 | Released run | 58.10 | 62.00 | 61.80 | 65.20 | 81.70 | 73.50 | 100/100 |

</details>

### Scratch answer and report metrics on scur0920

<details>
<summary>BRIGHT answer metrics for all domains, conditions and prompts</summary>

| Domain | Condition | Prompt | n | EM | F1 | BERTScore rescaled | BERTScore raw | Judge | Unparsed judges | Empty | Truncated | Mean answer words | Mean gold words |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| biology | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 103 | 0.00 | 16.57 | -18.59 | 79.98 | 46.12 | 0 | 1 | 1 | 80.16 | 301.99 |
| biology | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 103 | 0.00 | 22.17 | -20.93 | 79.59 | 74.27 | 0 | 1 | 1 | 724.46 | 301.99 |
| biology | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 103 | 0.00 | 13.23 | -14.67 | 80.65 | 34.76 | 0 | 0 | 0 | 44.64 | 301.99 |
| biology | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 103 | 0.00 | 23.43 | -14.93 | 80.60 | 75.63 | 0 | 0 | 0 | 675.98 | 301.99 |
| biology | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 103 | 0.00 | 7.32 | -18.95 | 79.92 | 14.47 | 0 | 0 | 0 | 24.01 | 301.99 |
| biology | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 103 | 0.00 | 22.82 | -15.64 | 80.48 | 72.23 | 0 | 0 | 0 | 681.28 | 301.99 |
| earth_science | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 116 | 0.00 | 13.85 | -15.50 | 80.51 | 40.22 | 0 | 0 | 0 | 54.97 | 205.40 |
| earth_science | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 116 | 0.00 | 18.38 | -21.87 | 79.43 | 74.22 | 0 | 1 | 1 | 720.50 | 205.40 |
| earth_science | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 116 | 0.00 | 13.89 | -13.20 | 80.90 | 38.32 | 0 | 0 | 0 | 43.22 | 205.40 |
| earth_science | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 116 | 0.00 | 20.27 | -15.75 | 80.46 | 79.66 | 0 | 0 | 0 | 669.94 | 205.40 |
| earth_science | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 116 | 0.00 | 10.81 | -16.79 | 80.29 | 24.48 | 0 | 0 | 0 | 32.31 | 205.40 |
| earth_science | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 116 | 0.00 | 19.65 | -16.40 | 80.35 | 74.78 | 0 | 0 | 0 | 680.72 | 205.40 |
| economics | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 103 | 0.00 | 13.28 | -21.29 | 79.53 | 33.20 | 0 | 1 | 1 | 75.15 | 292.92 |
| economics | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 103 | 0.00 | 18.98 | -19.63 | 79.81 | 62.96 | 0 | 0 | 0 | 833.50 | 292.92 |
| economics | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 103 | 0.00 | 12.56 | -16.70 | 80.30 | 27.57 | 0 | 0 | 0 | 46.16 | 292.92 |
| economics | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 103 | 0.00 | 19.53 | -18.34 | 80.03 | 62.14 | 0 | 0 | 0 | 801.82 | 292.92 |
| economics | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 103 | 0.00 | 9.23 | -18.14 | 80.06 | 18.01 | 0 | 0 | 0 | 33.41 | 292.92 |
| economics | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 103 | 0.00 | 19.25 | -18.70 | 79.97 | 60.10 | 0 | 0 | 0 | 812.64 | 292.92 |
| psychology | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 101 | 0.00 | 8.87 | -54.77 | 73.88 | 32.57 | 0 | 7 | 7 | 38.12 | 223.19 |
| psychology | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 101 | 0.00 | 17.26 | -21.20 | 79.54 | 59.75 | 0 | 0 | 0 | 795.85 | 223.19 |
| psychology | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 101 | 0.00 | 9.51 | -20.64 | 79.64 | 27.77 | 0 | 0 | 0 | 30.08 | 223.19 |
| psychology | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 101 | 0.00 | 18.85 | -18.81 | 79.95 | 62.28 | 0 | 0 | 0 | 727.09 | 223.19 |
| psychology | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 101 | 0.00 | 6.71 | -22.16 | 79.38 | 15.84 | 0 | 0 | 0 | 21.14 | 223.19 |
| psychology | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 101 | 0.00 | 18.13 | -20.21 | 79.71 | 57.33 | 0 | 0 | 0 | 750.84 | 223.19 |
| robotics | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 101 | 0.00 | 11.81 | -15.12 | 80.57 | 29.80 | 0 | 0 | 0 | 89.57 | 120.75 |
| robotics | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 101 | 0.00 | 12.88 | -17.87 | 80.11 | 52.92 | 0 | 0 | 0 | 619.54 | 120.75 |
| robotics | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 101 | 0.00 | 11.24 | -14.08 | 80.75 | 28.37 | 0 | 0 | 0 | 35 | 120.75 |
| robotics | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 101 | 0.00 | 13.05 | -22.51 | 79.32 | 56.78 | 0 | 1 | 1 | 605.08 | 120.75 |
| robotics | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 101 | 0.00 | 9.29 | -17.66 | 80.14 | 21.88 | 0 | 0 | 0 | 27.13 | 120.75 |
| robotics | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 101 | 0.00 | 13.01 | -17.70 | 80.13 | 55.30 | 0 | 0 | 0 | 620.57 | 120.75 |
| stackoverflow | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 117 | 0.00 | 14.00 | -20.46 | 79.67 | 48.12 | 0 | 3 | 3 | 48.98 | 237.53 |
| stackoverflow | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 117 | 0.00 | 18.89 | -6.41 | 82.04 | 67.22 | 0 | 0 | 0 | 514.12 | 237.53 |
| stackoverflow | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 117 | 0.00 | 13.33 | -12.53 | 81.01 | 47.52 | 0 | 0 | 0 | 37.24 | 237.53 |
| stackoverflow | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 117 | 0.00 | 19.05 | -5.96 | 82.12 | 65.68 | 0 | 0 | 0 | 522.90 | 237.53 |
| stackoverflow | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 117 | 0.00 | 13.64 | -11.84 | 81.12 | 45.81 | 0 | 0 | 0 | 35.53 | 237.53 |
| stackoverflow | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 117 | 0.00 | 19.15 | -5.98 | 82.11 | 67.35 | 0 | 0 | 0 | 510.13 | 237.53 |
| sustainable_living | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | short | 108 | 0.00 | 10.92 | -29.07 | 78.22 | 26.48 | 0 | 3 | 3 | 61.03 | 293.19 |
| sustainable_living | [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_closedbook/metrics.json) | long | 108 | 0.00 | 19.91 | -18.69 | 79.97 | 58.70 | 0 | 0 | 0 | 833.70 | 293.19 |
| sustainable_living | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | short | 108 | 0.00 | 9.98 | -13.77 | 80.80 | 18.29 | 0 | 0 | 0 | 41.08 | 293.19 |
| sustainable_living | [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_final_k5/metrics.json) | long | 108 | 0.00 | 21.30 | -15.78 | 80.46 | 57.82 | 0 | 0 | 0 | 773.18 | 293.19 |
| sustainable_living | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | short | 108 | 0.00 | 7.33 | -16.37 | 80.36 | 10.56 | 0 | 0 | 0 | 27.46 | 293.19 |
| sustainable_living | [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/rag_eval_r0_k5/metrics.json) | long | 108 | 0.00 | 20.88 | -16.15 | 80.40 | 57.82 | 0 | 0 | 0 | 781.26 | 293.19 |

</details>

<details>
<summary>BrowseComp-Plus answer metrics and diagnostics</summary>

| Condition | n | Accuracy | Calibration error | Calibration n | Mean confidence | EM | F1 | BERTScore rescaled | BERTScore raw | Citation coverage | Citation precision | Citation recall | Evidence in context | Gold in context | Missing exact-answer line | Unparsed judges | Empty | Truncated | API errors | Mean completion tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [rag_eval_closedbook](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/rag_eval_closedbook/metrics.json) | 830 | 1.20 | 59.55 | 722 | 66.37 | 0.96 | 4.21 | -63.36 | 72.43 | 0.12 | 0.00 | 0.00 | 0 | 0 | 108 | 0 | 108 | 73 | 35 | 12107.49 |
| [rag_eval_final_k5](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/rag_eval_final_k5/metrics.json) | 830 | 2.65 | 56.51 | 751 | 64.93 | 1.69 | 4.58 | -48.80 | 74.89 | 26.51 | 14.17 | 1.16 | 5.42 | 3.98 | 80 | 0 | 79 | 64 | 12 | 11259.59 |
| [rag_eval_r0_k5](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/rag_eval_r0_k5/metrics.json) | 830 | 2.65 | 56.54 | 744 | 64.62 | 1.45 | 5.19 | -52.78 | 74.21 | 22.53 | 14.72 | 0.85 | 4.82 | 2.89 | 87 | 0 | 86 | 73 | 7 | 12103.48 |

</details>

<details>
<summary>CRUX and CAsT full and five-topic pilot report metrics</summary>

| Dataset | Condition | k | τ | n | Coverage | Coverage all | Mean rating | ROUGE-1 | ROUGE-2 | ROUGE-L | F1 | BERTScore rescaled | BERTScore raw | Reference judge |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cast2020 | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 0 | 3 | 25 | 43.74 | 43.48 | 2.51 | — | — | — | — | — | — | — |
| cast2020 | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 20 | 3 | 25 | 41.65 | 41.38 | 2.27 | — | — | — | — | — | — | — |
| cast2020 | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 4 | 3 | 25 | 61.10 | 61.50 | 2.98 | — | — | — | — | — | — | — |
| cast2020 | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 20 | 3 | 25 | 43.89 | 43.49 | 2.22 | — | — | — | — | — | — | — |
| crux_duc04 | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 0 | 3 | 50 | 28.30 | 26.93 | 1.64 | 32.23 | 5.97 | 14.27 | 24.71 | -0.81 | 82.99 | 41.40 |
| crux_duc04 | [crux_rag_closedbook_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_closedbook_lim5/metrics.json) | 0 | 3 | 5 | 24.29 | 24.00 | 1.52 | 33.51 | 6.71 | 14.79 | 25.89 | -1.09 | 82.94 | 50.00 |
| crux_duc04 | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 20 | 3 | 50 | 53.99 | 51.33 | 2.67 | 38.42 | 9.05 | 15.96 | 30.33 | 6.89 | 84.28 | 64.80 |
| crux_duc04 | [crux_rag_final_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_final_k20_lim5/metrics.json) | 20 | 3 | 5 | 51.33 | 50.67 | 2.79 | 39.92 | 9.93 | 16.92 | 31.64 | 8.64 | 84.58 | 76.00 |
| crux_duc04 | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 0 | 3 | 50 | 94.64 | 93.60 | 4.45 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 99.60 |
| crux_duc04 | [crux_rag_oracle_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_oracle_lim5/metrics.json) | 0 | 3 | 5 | 93.33 | 92.00 | 4.51 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| crux_duc04 | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 20 | 3 | 50 | 50.94 | 48.67 | 2.61 | 38.62 | 9.48 | 16.35 | 30.28 | 7.11 | 84.32 | 63.80 |
| crux_duc04 | [crux_rag_r0_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_r0_k20_lim5/metrics.json) | 20 | 3 | 5 | 47.24 | 46.67 | 2.59 | 41.41 | 9.95 | 17.10 | 32.56 | 7.97 | 84.47 | 72.00 |
| crux_multinews | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 0 | 3 | 100 | 27.14 | 23.60 | 1.45 | 29.03 | 4.22 | 13.28 | 21.81 | -2.00 | 82.79 | 27.85 |
| crux_multinews | [crux_rag_closedbook_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_closedbook_lim5/metrics.json) | 0 | 3 | 5 | 22.86 | 18.00 | 1.16 | 25.85 | 3.18 | 12.28 | 17.97 | -3.31 | 82.56 | 32.00 |
| crux_multinews | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 20 | 3 | 100 | 61.15 | 53.40 | 2.84 | 36.93 | 8.88 | 16.56 | 28.63 | 8.83 | 84.61 | 67.85 |
| crux_multinews | [crux_rag_final_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_final_k20_lim5/metrics.json) | 20 | 3 | 5 | 47.71 | 34.00 | 1.92 | 32.07 | 5.71 | 14.24 | 23.08 | 3.78 | 83.76 | 54.00 |
| crux_multinews | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 0 | 3 | 100 | 95.59 | 94.60 | 4.72 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| crux_multinews | [crux_rag_oracle_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_oracle_lim5/metrics.json) | 0 | 3 | 5 | 97.50 | 96.00 | 4.82 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| crux_multinews | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 20 | 3 | 100 | 56.42 | 47.80 | 2.65 | 36.42 | 8.31 | 16.07 | 28.35 | 8.71 | 84.59 | 63.20 |
| crux_multinews | [crux_rag_r0_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_r0_k20_lim5/metrics.json) | 20 | 3 | 5 | 46.43 | 32.00 | 2.06 | 31.39 | 6.29 | 14.68 | 23.66 | 3.48 | 83.71 | 62.00 |

| Dataset | Condition | Mean words | Mean reference words | Empty | Truncated | Unparsed ratings | Unparsed reference judges |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cast2020 | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 267.48 | — | 0 | 0 | 0 | — |
| cast2020 | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 281.20 | — | 0 | 0 | 0 | — |
| cast2020 | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 277.24 | — | 0 | 0 | 0 | — |
| cast2020 | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 279.56 | — | 0 | 0 | 0 | — |
| crux_duc04 | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 265.96 | 418.28 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_closedbook_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_closedbook_lim5/metrics.json) | 268.00 | 419.20 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 278.06 | 418.28 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_final_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_final_k20_lim5/metrics.json) | 280.20 | 419.20 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 418.28 | 418.28 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_oracle_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_oracle_lim5/metrics.json) | 419.20 | 419.20 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 277.32 | 418.28 | 0 | 0 | 0 | 0 |
| crux_duc04 | [crux_rag_r0_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/crux_rag_r0_k20_lim5/metrics.json) | 287.00 | 419.20 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_closedbook](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_closedbook/metrics.json) | 272.34 | 226.29 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_closedbook_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_closedbook_lim5/metrics.json) | 282.80 | 223.20 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_final_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_final_k20/metrics.json) | 278.97 | 226.29 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_final_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_final_k20_lim5/metrics.json) | 294.00 | 223.20 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_oracle](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_oracle/metrics.json) | 226.29 | 226.29 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_oracle_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_oracle_lim5/metrics.json) | 223.20 | 223.20 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_r0_k20](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_r0_k20/metrics.json) | 279.50 | 226.29 | 0 | 0 | 0 | 0 |
| crux_multinews | [crux_rag_r0_k20_lim5](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/crux_rag_r0_k20_lim5/metrics.json) | 280.40 | 223.20 | 0 | 0 | 0 | 0 |

</details>

### Qwen3.6 API reported run and log inventory

The folders in the first table are under `/scratch-shared/scur0920/thinkqe/outputs/`. The dedicated logs listed in the second table were checked as paths. These are job and artifact identifiers from the Git project report.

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

21 of 21 referenced retrieval log files were readable.

<details>
<summary>Trajectory checks and generation diagnostics for 13 production runs</summary>

| Run | Check | Generations | Stop finish | Length finish | Missing think split | Mean completion tokens | Filtered documents | Deepest rank read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 618 | 617 | 1 | 1 | 2801 | 769 | 13 |
| [browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0/check_trajectory_report.txt) | Passed | 4980 | 4980 | 0 | 0 | 3343 | 5762 | 13 |
| [cast2020_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 150 | 150 | 0 | 0 | 2689 | 174 | 12 |
| [crux_duc04_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 300 | 297 | 3 | 3 | 3842 | 435 | 12 |
| [crux_multinews_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 600 | 594 | 6 | 6 | 3454 | 857 | 12 |
| [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 258 | 258 | 0 | 0 | 1778 | 363 | 13 |
| [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 324 | 324 | 0 | 0 | 1692 | 469 | 12 |
| [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 696 | 694 | 2 | 2 | 3011 | 855 | 12 |
| [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 618 | 618 | 0 | 0 | 3549 | 822 | 12 |
| [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 606 | 605 | 1 | 1 | 3133 | 724 | 12 |
| [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 606 | 606 | 0 | 0 | 3659 | 800 | 14 |
| [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 702 | 702 | 0 | 0 | 3436 | 873 | 13 |
| [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0/check_trajectory_report.txt) | Passed | 648 | 648 | 0 | 0 | 3149 | 866 | 12 |

</details>

<details>
<summary>Shared and local Slurm log filenames</summary>

| Source | Log |
| --- | --- |
| scur0920 | [check_bc_29626458.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/check_bc_29626458.out) |
| scur0920 | [crux_rag_29875445.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/crux_rag_29875445.out) |
| scur0920 | [crux_rag_29875447.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/crux_rag_29875447.out) |
| scur0920 | [crux_rag_29947778.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/crux_rag_29947778.out) |
| scur0920 | [crux_rag_30023152.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/crux_rag_30023152.out) |
| scur0920 | [rag_eval_29425767.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29425767.out) |
| scur0920 | [rag_eval_29461415.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29461415.out) |
| scur0920 | [rag_eval_29617036.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29617036.out) |
| scur0920 | [rag_eval_29617116.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29617116.out) |
| scur0920 | [rag_eval_29890460.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_29890460.out) |
| scur0920 | [rag_eval_bc_29943794.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_bc_29943794.out) |
| scur0920 | [rag_eval_bc_29943794_final.log](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_bc_29943794_final.log) |
| scur0920 | [rag_eval_bc_29943794_r0.log](/scratch-shared/scur0920/thinkqe/outputs/_logs/rag_eval_bc_29943794_r0.log) |
| scur0920 | [thinkqe_tqe_biology_Qwen3.6_b_s0_29421416.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_biology_Qwen3.6_b_s0_29421416.out) |
| scur0920 | [thinkqe_tqe_biology_Qwen3.6_b_s0_29424040.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_biology_Qwen3.6_b_s0_29424040.out) |
| scur0920 | [thinkqe_tqe_dl19_Qwen3.6_smoke5r1_s0_29396203.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_dl19_Qwen3.6_smoke5r1_s0_29396203.out) |
| scur0920 | [thinkqe_tqe_earth_science_Qwen3.6_b_s0_29421417.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_earth_science_Qwen3.6_b_s0_29421417.out) |
| scur0920 | [thinkqe_tqe_economics_Qwen3.6_b_s0_29421418.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_economics_Qwen3.6_b_s0_29421418.out) |
| scur0920 | [thinkqe_tqe_psychology_Qwen3.6_b_s0_29421419.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_psychology_Qwen3.6_b_s0_29421419.out) |
| scur0920 | [thinkqe_tqe_robotics_Qwen3.6_b_s0_29421420.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_robotics_Qwen3.6_b_s0_29421420.out) |
| scur0920 | [thinkqe_tqe_stackoverflow_Qwen3.6_b_s0_29421421.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_stackoverflow_Qwen3.6_b_s0_29421421.out) |
| scur0920 | [thinkqe_tqe_sustainable_living_Qwen3.6_b_s0_29421422.out](/scratch-shared/scur0920/thinkqe/outputs/_logs/thinkqe_tqe_sustainable_living_Qwen3.6_b_s0_29421422.out) |
| Working tree | [bright_index_29398485.out](bright_index_29398485.out) |
| Working tree | [thinkqe_tqe_biology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051961.out](thinkqe_tqe_biology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051961.out) |
| Working tree | [thinkqe_tqe_biology_Qwen3.6-27B-FP8_ada-ranking-convergence_qwen36-smoke_b_s0_30050563.out](thinkqe_tqe_biology_Qwen3.6-27B-FP8_ada-ranking-convergence_qwen36-smoke_b_s0_30050563.out) |
| Working tree | [thinkqe_tqe_earth_science_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051962.out](thinkqe_tqe_earth_science_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051962.out) |
| Working tree | [thinkqe_tqe_economics_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051963.out](thinkqe_tqe_economics_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051963.out) |
| Working tree | [thinkqe_tqe_psychology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051964.out](thinkqe_tqe_psychology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051964.out) |
| Working tree | [thinkqe_tqe_psychology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30053734.out](thinkqe_tqe_psychology_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30053734.out) |
| Working tree | [thinkqe_tqe_robotics_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051965.out](thinkqe_tqe_robotics_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051965.out) |
| Working tree | [thinkqe_tqe_stackoverflow_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051966.out](thinkqe_tqe_stackoverflow_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051966.out) |
| Working tree | [thinkqe_tqe_sustainable_living_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051967.out](thinkqe_tqe_sustainable_living_Qwen3.6-27B-FP8_ada-ranking-convergence_j080-r3_b_s0_30051967.out) |

</details>

### Source artifact coverage

The legacy baseline directory contains the surviving [RM3 biology ranking](/scratch-shared/scur0900/thinkqe/outputs/baselines/rm3/biology.trec). In the API output directories, each completed answer condition has aggregate `metrics.json`. Use the corresponding subdirectory for per-query TSVs and to locate the prompt, answer and judge files. The branch report records scratch retention of roughly 14 days without use.

<details>
<summary>Nonempty run directories and surviving raw artifacts</summary>

| Owner | Run directory | Metric JSON rounds | Ranking TREC rounds | Response JSON rounds | Additional files |
| --- | --- | --- | --- | --- | --- |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | feedback passages, topic records |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | 3 | 1, 2, 3 | — |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | 3 | 1, 2, 3 | — |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__noaccum_batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__noaccum_batched_s1) | — | 0 | — | — |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__noboth_batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__noboth_batched_s0) | 0 | — | — | — |
| scur0900 | [biology_DeepSeek-R1-Distill-Qwen-14B__noboth_batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_DeepSeek-R1-Distill-Qwen-14B__noboth_batched_s1) | — | — | — | `extra_args.txt` |
| scur0900 | [biology_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [biology_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [biology_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [biology_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [biology_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [biology_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/biology_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0900 | [dl19_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl19_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl19_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl19_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, feedback passages, topic records |
| scur0900 | [dl19_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s1) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, feedback passages |
| scur0900 | [dl19_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl19_Qwen3.8-27B__batched_s2) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, feedback passages |
| scur0900 | [dl20_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl20_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl20_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [dl20_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | `extra_args.txt` |
| scur0900 | [dl20_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | `extra_args.txt` |
| scur0900 | [dl20_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/dl20_Qwen3.8-27B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | `extra_args.txt` |
| scur0900 | [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | 3 | 1, 2, 3 | — |
| scur0900 | [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | 3 | 1, 2, 3 | — |
| scur0900 | [earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | 3 | 1, 2, 3 | — |
| scur0900 | [earth_science_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [earth_science_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [earth_science_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [earth_science_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [earth_science_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [earth_science_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/earth_science_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0900 | [economics_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [economics_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [economics_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [economics_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/economics_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0900 | [psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s0) | 0, 1, 2 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s1) | 0, 1, 2 | — | 1, 2, 3 | — |
| scur0900 | [psychology_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/psychology_Qwen3.8-27B__batched_s2) | 0, 1, 2 | — | 1, 2, 3 | — |
| scur0900 | [robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [robotics_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [robotics_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [robotics_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/robotics_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0900 | [stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [stackoverflow_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [stackoverflow_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [stackoverflow_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/stackoverflow_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0900 | [sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_DeepSeek-R1-Distill-Qwen-14B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_Qwen3-8B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s0) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_Qwen3-8B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s1) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_Qwen3-8B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3-8B__batched_s2) | 0, 1, 2, 3 | — | 1, 2, 3 | — |
| scur0900 | [sustainable_living_Qwen3.8-27B__batched_s0](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s0) | 0 | — | 1 | — |
| scur0900 | [sustainable_living_Qwen3.8-27B__batched_s1](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s1) | 0 | — | 1 | — |
| scur0900 | [sustainable_living_Qwen3.8-27B__batched_s2](/scratch-shared/scur0900/thinkqe/outputs/sustainable_living_Qwen3.8-27B__batched_s2) | 0 | — | 1 | — |
| scur0920 | [biology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/biology_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_DeepSeek-R1-0528-Qwen3-8B__smoke20_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| scur0920 | [browsecomp_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/browsecomp_Qwen3.6__batched_s0) | — | — | — | Permission denied |
| scur0920 | [cast2020_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/cast2020_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `coverage_per_round.txt`, `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 4 answer conditions |
| scur0920 | [crux_duc04_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/crux_duc04_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `coverage_per_round.txt`, `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 8 answer conditions |
| scur0920 | [crux_multinews_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/crux_multinews_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `coverage_per_round.txt`, `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 8 answer conditions |
| scur0920 | [dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_DeepSeek-R1-Distill-Qwen-1.5B__tlogb_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| scur0920 | [dl19_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| scur0920 | [dl19_Qwen3.6__smoke5r1_s0](/scratch-shared/scur0920/thinkqe/outputs/dl19_Qwen3.6__smoke5r1_s0) | 0, 1 | 0, 1 | 1 | `extra_args.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| scur0920 | [dl20_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/dl20_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| scur0920 | [earth_science_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/earth_science_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [economics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/economics_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [psychology_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/psychology_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [robotics_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/robotics_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [stackoverflow_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/stackoverflow_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| scur0920 | [sustainable_living_Qwen3.6__batched_s0](/scratch-shared/scur0920/thinkqe/outputs/sustainable_living_Qwen3.6__batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `extra_args.txt`, `metrics_per_round.txt`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records, 3 answer conditions |
| araudvee | [biology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [biology_Qwen3.6-27B-FP8__ada-ranking-convergence_qwen36-smoke_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6-27B-FP8__ada-ranking-convergence_qwen36-smoke_batched_s0) | — | — | — | `run_config.json` |
| araudvee | [biology_Qwen3.6__ada-ranking-convergence_j080-r3-serial_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_j080-r3-serial_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [biology_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [biology_Qwen3.6__ada-ranking-convergence_smoke_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-ranking-convergence_smoke_s0) | 0, 1 | 0, 1 | 1 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, feedback passages, topic records |
| araudvee | [biology_Qwen3.6__ada-semantic-novelty_smoke-gpu_s0](/scratch-shared/araudvee/thinkqe/outputs/biology_Qwen3.6__ada-semantic-novelty_smoke-gpu_s0) | 0, 1 | 0, 1 | 1 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [earth_science_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/earth_science_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [earth_science_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/earth_science_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [economics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/economics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [economics_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/economics_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [psychology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/psychology_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [psychology_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/psychology_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [robotics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/robotics_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [robotics_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/robotics_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [stackoverflow_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/stackoverflow_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [stackoverflow_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/stackoverflow_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [sustainable_living_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0](/scratch-shared/araudvee/thinkqe/outputs/sustainable_living_Qwen3.6-27B-FP8__ada-ranking-convergence_j080-r3_batched_s0) | 0, 1, 2, 3 | 0, 1, 2, 3 | 1, 2, 3 | `adaptive_summary.json`, `extra_args.txt`, `final_result_retrieval.trec`, `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |
| araudvee | [sustainable_living_Qwen3.6__ada-ranking-convergence_j080-r3_s0](/scratch-shared/araudvee/thinkqe/outputs/sustainable_living_Qwen3.6__ada-ranking-convergence_j080-r3_s0) | 0 | 0 | — | `run_config.json`, `trajectory.jsonl`, feedback passages, topic records |

</details>
