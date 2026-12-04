# ThinkQE experiment results

Availability checked on **2026-12-03** on Snellius. The tables cover retrieval, answer generation, coverage, adaptive stopping, and the query- and document-level analyses. The scratch appendices retain individual seeds, intermediate rounds, pilot conditions, and source filenames. Scores reproduced from saved rankings are identified separately from scores read from experiment outputs or retained in the draft.

## What the results support

- **Query expansion improves retrieval.** Qwen3.6 API runs move TREC DL19 and DL20 nDCG@10 from 50.6 / 48.0 to 67.4 / 67.7. On the seven BRIGHT StackExchange domains, the same runs rise from 17.2 to 37.8. Round 1 already reaches 37.0 on BRIGHT. The difficulty analysis finds that high-baseline queries lose nDCG@10 on average in rounds 2 and 3.
- **Ranking convergence reduced expansion work in the local AdaThinkQE runs.** It averaged 38.55 nDCG@10 across seven domains at seed 0 and stopped 505 of 749 queries before the cap. It used 1,718 rounds, 23.54% fewer than the fixed three-round budget. The AdaThinkQE section reports query-level standard deviations.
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
- [Retrieval dynamics](#retrieval-dynamics)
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
| `/scratch-shared/scur0900/thinkqe/shared_data/bright_data` | Qrels and index directories accessible. Shared query folder is empty. | [Working-tree query TSVs](bright/data/pyserini_queries/) and [working-tree qrel TSVs](bright/data/pyserini_qrels/) include the seven StackExchange domains and five additional BRIGHT domains. |
| Other owner-restricted locations | Permission denied | The `scur0900/thinkqe` parent cannot be listed, but known child paths can be traversed. The `scur0920` model, Pyserini and API caches, CoverageBench data folder, and the other users' source home folders are also restricted. |

### Git refs reviewed

| Ref | Commit | Result-bearing material |
| --- | --- | --- |
| `origin/main` | `695546e` | [ThinkQE results report](https://github.com/damidirad/Think_QE_IR2/blob/695546e9bc906ed52e5f1b342ccaf6907b7cdbb4/snellius/RESULTS_Qwen3.6.md) with full draft and extension tables. The [scratch report](/scratch-shared/scur0920/thinkqe/outputs/RESULTS_Qwen3.6.md) agrees on result tables. Git adds the dedicated log locations. |
| `main` | `c0c5df7` | Earlier local tip with BrowseComp-Plus preparation and trajectory checks. |
| `extensions/adaptive_rounds` and `origin/extensions/adaptive_rounds` | `5ec822b` plus working tree | [AdaThinkQE BRIGHT report](snellius/ADATHINKQE_BRIGHT_RESULTS.md) and current Snellius output files. |
| `analysis/thinkqe-retrieval-behavior` and `origin/analysis/thinkqe-retrieval-behavior` | `352b830` | [Query-difficulty CSVs](https://github.com/damidirad/Think_QE_IR2/tree/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results) and [retrieval-dynamics scripts](https://github.com/damidirad/Think_QE_IR2/tree/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/retrieval_dynamics). Git history also retains a preliminary biology table and plots. |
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

| Round | DL19 R@5 | DL19 R@10 | DL20 R@5 | DL20 R@10 |
|---|---|---|---|---|
| 0 (BM25) | 11.4 | 17.5 | 15.8 | 24.7 |
| 1 | 15.5 | 23.6 | 23.7 | 35.6 |
| 2 | 15.5 | 24.6 | 24.3 | 34.5 |
| 3 | 16.2 | 25.0 | 25.2 | 35.0 |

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
| **Qwen3.6 (API, not in paper)** | Ours, 1 seed | **56.7** | **58.1** | 29.2 | 38.4 | **23.6** | **30.4** | 28.4 | **37.8** |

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

The local lexical-gain runs at 0.10 are reported as **ThinkQE (fixed 3 rounds), Qwen3.6-27B-FP8**. Every query used all three rounds. The local baseline averaged 38.01 nDCG@10 across the seven splits. [Local baseline results and lexical-gain analysis](snellius/bright_lexical_gain/README.md)

Seven production runs used local `Qwen/Qwen3.6-27B-FP8` through vLLM with seed 0, temperature 0.7, two samples per expansion round, five feedback passages, passage filtering, and accumulated expansions. BM25 is round 0. Ranking convergence stops at top-10 Jaccard ≥ 0.80, with a cap of three expansion rounds.

nDCG@10 ranges from 0 to 100. Each cell gives the mean followed by the population standard deviation (SD). Domain and pooled rows measure spread across queries. The macro row weights the seven domain means equally and its SD measures spread across those means. Δ is the signed AdaThinkQE minus fixed-round ThinkQE score, paired by query. Its SD is nonnegative. Each ThinkQE configuration has one completed seed, so between-seed standard deviation is unavailable.

| BRIGHT domain | Queries | BM25 | AdaThinkQE (ranking convergence) | ThinkQE (API, 3 rounds) | Δ AdaThinkQE − ThinkQE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Biology | 103 | 18.45 (SD 26.45) | 56.40 (SD 35.92) | 56.69 (SD 35.47) | -0.29 (SD 9.38) |
| Earth Science | 116 | 28.45 (SD 30.55) | 58.60 (SD 34.56) | 58.05 (SD 34.30) | +0.55 (SD 12.98) |
| Economics | 103 | 16.45 (SD 29.10) | 29.40 (SD 34.10) | 29.19 (SD 34.41) | +0.21 (SD 8.88) |
| Psychology | 101 | 13.42 (SD 27.34) | 40.97 (SD 36.57) | 38.43 (SD 35.68) | +2.54 (SD 11.76) |
| Robotics | 101 | 10.91 (SD 21.49) | 22.57 (SD 30.64) | 23.59 (SD 31.87) | -1.02 (SD 11.06) |
| Stack Overflow | 117 | 16.60 (SD 28.89) | 33.08 (SD 34.11) | 30.40 (SD 33.71) | +2.68 (SD 13.52) |
| Sustainable Living | 108 | 16.13 (SD 26.69) | 28.81 (SD 32.77) | 28.40 (SD 31.66) | +0.41 (SD 10.14) |
| **Seven-domain macro mean** | 749 | 17.20 (SD 5.13) | 38.55 (SD 13.04) | 37.82 (SD 13.02) | +0.73 (SD 1.28) |
| **All queries pooled** | 749 | 17.40 (SD 27.94) | 38.76 (SD 36.56) | 38.01 (SD 36.33) | +0.76 (SD 11.37) |

The fixed-round reference uses round-3 rankings from the separately generated Qwen3.6 API ThinkQE runs. Both conditions use the same domain queries and judgments. AdaThinkQE averages +0.73 nDCG@10 points across domains in this comparison. The runs used different serving backends and generation trajectories, so the score difference cannot be attributed to early stopping alone.

| BRIGHT domain | AdaThinkQE stops in rounds 1 / 2 / 3 | AdaThinkQE rounds | ThinkQE stops in rounds 1 / 2 / 3 | ThinkQE rounds |
| --- | ---: | ---: | ---: | ---: |
| Biology | 3 / 66 / 34 | 2.30 (SD 0.52) | 0 / 0 / 103 | 3.00 (SD 0.00) |
| Earth Science | 1 / 83 / 32 | 2.27 (SD 0.46) | 0 / 0 / 116 | 3.00 (SD 0.00) |
| Economics | 4 / 69 / 30 | 2.25 (SD 0.52) | 0 / 0 / 103 | 3.00 (SD 0.00) |
| Psychology | 1 / 72 / 28 | 2.27 (SD 0.46) | 0 / 0 / 101 | 3.00 (SD 0.00) |
| Robotics | 5 / 58 / 38 | 2.33 (SD 0.56) | 0 / 0 / 101 | 3.00 (SD 0.00) |
| Stack Overflow | 6 / 60 / 51 | 2.38 (SD 0.58) | 0 / 0 / 117 | 3.00 (SD 0.00) |
| Sustainable Living | 4 / 73 / 31 | 2.25 (SD 0.51) | 0 / 0 / 108 | 3.00 (SD 0.00) |
| **All queries** | 24 / 481 / 244 | 2.29 (SD 0.52) | 0 / 0 / 749 | 3.00 (SD 0.00) |

Ranking convergence stopped **505 of 749 queries (67.4%)** before the cap. It used **1,718 expansion rounds** (3,436 generation samples), **529 fewer rounds (23.54%)** than the fixed three-round budget of 2,247. Stopping-round standard deviations are across queries and generation counts come from the completed histories.

Per-query scores come from `trec_eval -c -q -m ndcg_cut.10` using the working-tree BRIGHT qrels. The inputs are `bm25-aug0_result_retrieval.trec` and `final_result_retrieval.trec` in the ranking-convergence runs and `bm25-aug3_result_retrieval.trec` in the fixed-round runs. The evaluator reproduced every saved domain mean. For scores or stopping rounds $x_i$, population variance is $\sum_i (x_i - \bar{x})^2/n$, and standard deviation is its square root. Here $n$ counts queries in the domain or pooled rows and domains in the macro row. Stopping rounds come from `adaptive_summary.json`. The Psychology run reused saved generations after a Lucene clause-limit failure. [AdaThinkQE outputs](/scratch-shared/araudvee/thinkqe/outputs) · [Fixed-round ThinkQE outputs](/scratch-shared/scur0920/thinkqe/outputs)

## Retrieval dynamics

### BRIGHT difficulty and expansion rounds

The analysis branch identifies the backbone as DeepSeek-R1-Distill-Qwen-14B. Its CSV tracks 749 queries × 3 seeds. The original draft tables below use pooled query averages and nDCG@10 on the 0–1 scale. Initial BM25 nDCG@10 defines Zero (=0), Low (>0 through 0.25), Medium (>0.25 through 0.50) and High (>0.50).

| Difficulty | N | BM25 | R1 | R2 | R3 |
|---|---|---|---|---|---|
| Zero | 454 | 0.0000 | 0.1462 | 0.1824 | 0.1882 |
| Low | 99 | 0.1627 | 0.3532 | 0.3782 | 0.3811 |
| Medium | 94 | 0.3668 | 0.5852 | 0.5953 | 0.5915 |
| High | 102 | 0.7701 | 0.8227 | 0.8106 | 0.8044 |
| **Overall** | 749 | 0.1724 | 0.3208 | 0.3457 | 0.3482 |

The oracle chooses the best round from 0 to 3 using judgments and measures the available headroom over the fixed third round. Among zero-baseline query-seed observations, 35.39% first achieve a positive score in round 1, 4.26% in round 2, 1.84% in round 3, and 58.52% never achieve a positive score.

| Difficulty | R0→R1 | R1→R2 | R2→R3 | Oracle |
|---|---|---|---|---|
| Zero | +0.1462 | +0.0362 | +0.0057 | +0.0165 |
| Low | +0.1905 | +0.0250 | +0.0028 | +0.0440 |
| Medium | +0.2185 | +0.0101 | −0.0038 | +0.0622 |
| High | +0.0526 | −0.0121 | −0.0062 | +0.0762 |
| **Overall** | +0.1484 | +0.0249 | +0.0025 | +0.0340 |

**All 28 domain × difficulty groups**

| domain | difficulty | n_queries | mean_baseline | mean_final | mean_improvement | median_improvement | mean_seed_sd | consistent_wins | consistent_losses | any_losses | mixed_outcomes | rescued_any | rescued_all | consistent_wins_pct | consistent_losses_pct | any_losses_pct | mixed_outcomes_pct | rescued_any_pct | rescued_all_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| biology | Zero | 59 | 0.000000 | 0.297749 | 0.297749 | 0.175000 | 0.066390 | 26 | 0 | 0 | 0 | 35 | 26 | 44.067797 | 0.000000 | 0.000000 | 0.000000 | 59.322034 | 44.067797 |
| biology | Low | 13 | 0.179200 | 0.477149 | 0.297949 | 0.276833 | 0.038324 | 10 | 1 | 2 | 1 | 0 | 0 | 76.923077 | 7.692308 | 15.384615 | 7.692308 | 0.000000 | 0.000000 |
| biology | Medium | 15 | 0.353880 | 0.678900 | 0.325020 | 0.435500 | 0.067280 | 12 | 1 | 2 | 1 | 0 | 0 | 80.000000 | 6.666667 | 13.333333 | 6.666667 | 0.000000 | 0.000000 |
| biology | High | 16 | 0.697113 | 0.866971 | 0.169858 | 0.108217 | 0.049559 | 9 | 0 | 2 | 2 | 0 | 0 | 56.250000 | 0.000000 | 12.500000 | 12.500000 | 0.000000 | 0.000000 |
| earth_science | Zero | 45 | 0.000000 | 0.296371 | 0.296371 | 0.067500 | 0.033104 | 20 | 0 | 0 | 0 | 24 | 20 | 44.444444 | 0.000000 | 0.000000 | 0.000000 | 53.333333 | 44.444444 |
| earth_science | Low | 21 | 0.188990 | 0.473811 | 0.284821 | 0.267800 | 0.040389 | 19 | 0 | 0 | 0 | 0 | 0 | 90.476190 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| earth_science | Medium | 23 | 0.372143 | 0.670213 | 0.298070 | 0.295367 | 0.031395 | 16 | 2 | 3 | 1 | 0 | 0 | 69.565217 | 8.695652 | 13.043478 | 4.347826 | 0.000000 | 0.000000 |
| earth_science | High | 27 | 0.735189 | 0.786123 | 0.050935 | 0.005367 | 0.033357 | 13 | 4 | 7 | 1 | 0 | 0 | 48.148148 | 14.814815 | 25.925926 | 3.703704 | 0.000000 | 0.000000 |
| economics | Zero | 62 | 0.000000 | 0.135079 | 0.135079 | 0.000000 | 0.028976 | 15 | 0 | 0 | 0 | 20 | 15 | 24.193548 | 0.000000 | 0.000000 | 0.000000 | 32.258065 | 24.193548 |
| economics | Low | 18 | 0.131683 | 0.287565 | 0.155881 | 0.099433 | 0.058491 | 13 | 3 | 4 | 1 | 0 | 0 | 72.222222 | 16.666667 | 22.222222 | 5.555556 | 0.000000 | 0.000000 |
| economics | Medium | 10 | 0.343540 | 0.531993 | 0.188453 | 0.222067 | 0.030040 | 6 | 2 | 3 | 1 | 0 | 0 | 60.000000 | 20.000000 | 30.000000 | 10.000000 | 0.000000 | 0.000000 |
| economics | High | 13 | 0.856646 | 0.802172 | -0.054474 | -0.044267 | 0.073162 | 2 | 3 | 8 | 2 | 0 | 0 | 15.384615 | 23.076923 | 61.538462 | 15.384615 | 0.000000 | 0.000000 |
| psychology | Zero | 72 | 0.000000 | 0.270506 | 0.270506 | 0.094350 | 0.062925 | 29 | 0 | 0 | 0 | 41 | 29 | 40.277778 | 0.000000 | 0.000000 | 0.000000 | 56.944444 | 40.277778 |
| psychology | Low | 11 | 0.166973 | 0.462209 | 0.295236 | 0.179067 | 0.046875 | 8 | 1 | 2 | 1 | 0 | 0 | 72.727273 | 9.090909 | 18.181818 | 9.090909 | 0.000000 | 0.000000 |
| psychology | Medium | 8 | 0.377775 | 0.634912 | 0.257137 | 0.257817 | 0.067929 | 7 | 0 | 0 | 0 | 0 | 0 | 87.500000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| psychology | High | 10 | 0.869070 | 0.940950 | 0.071880 | 0.021250 | 0.030807 | 5 | 0 | 2 | 1 | 0 | 0 | 50.000000 | 0.000000 | 20.000000 | 10.000000 | 0.000000 | 0.000000 |
| robotics | Zero | 72 | 0.000000 | 0.101514 | 0.101514 | 0.000000 | 0.037870 | 10 | 0 | 0 | 0 | 22 | 10 | 13.888889 | 0.000000 | 0.000000 | 0.000000 | 30.555556 | 13.888889 |
| robotics | Low | 10 | 0.147230 | 0.281227 | 0.133997 | 0.103367 | 0.060601 | 6 | 2 | 3 | 1 | 0 | 0 | 60.000000 | 20.000000 | 30.000000 | 10.000000 | 0.000000 | 0.000000 |
| robotics | Medium | 11 | 0.365255 | 0.453758 | 0.088503 | 0.072500 | 0.139778 | 7 | 0 | 3 | 3 | 0 | 0 | 63.636364 | 0.000000 | 27.272727 | 27.272727 | 0.000000 | 0.000000 |
| robotics | High | 8 | 0.691512 | 0.736058 | 0.044546 | 0.134167 | 0.067723 | 3 | 2 | 3 | 1 | 0 | 0 | 37.500000 | 25.000000 | 37.500000 | 12.500000 | 0.000000 | 0.000000 |
| stackoverflow | Zero | 77 | 0.000000 | 0.135585 | 0.135585 | 0.000000 | 0.029046 | 25 | 0 | 0 | 0 | 31 | 25 | 32.467532 | 0.000000 | 0.000000 | 0.000000 | 40.259740 | 32.467532 |
| stackoverflow | Low | 11 | 0.160455 | 0.330427 | 0.169973 | 0.132800 | 0.077690 | 7 | 2 | 3 | 1 | 0 | 0 | 63.636364 | 18.181818 | 27.272727 | 9.090909 | 0.000000 | 0.000000 |
| stackoverflow | Medium | 15 | 0.367620 | 0.551678 | 0.184058 | 0.228133 | 0.079467 | 9 | 2 | 4 | 1 | 0 | 0 | 60.000000 | 13.333333 | 26.666667 | 6.666667 | 0.000000 | 0.000000 |
| stackoverflow | High | 14 | 0.839171 | 0.783143 | -0.056029 | -0.024900 | 0.068008 | 4 | 4 | 7 | 0 | 0 | 0 | 28.571429 | 28.571429 | 50.000000 | 0.000000 | 0.000000 | 0.000000 |
| sustainable_living | Zero | 67 | 0.000000 | 0.133206 | 0.133206 | 0.000000 | 0.033967 | 19 | 0 | 0 | 0 | 27 | 19 | 28.358209 | 0.000000 | 0.000000 | 0.000000 | 40.298507 | 28.358209 |
| sustainable_living | Low | 15 | 0.157820 | 0.324260 | 0.166440 | 0.120433 | 0.064972 | 8 | 2 | 7 | 3 | 0 | 0 | 53.333333 | 13.333333 | 46.666667 | 20.000000 | 0.000000 | 0.000000 |
| sustainable_living | Medium | 12 | 0.384817 | 0.528367 | 0.143550 | 0.113200 | 0.063450 | 7 | 1 | 3 | 1 | 0 | 0 | 58.333333 | 8.333333 | 25.000000 | 8.333333 | 0.000000 | 0.000000 |
| sustainable_living | High | 14 | 0.745500 | 0.732862 | -0.012638 | 0.000000 | 0.050913 | 4 | 4 | 6 | 0 | 0 | 0 | 28.571429 | 28.571429 | 42.857143 | 0.000000 | 0.000000 | 0.000000 |

[Branch CSV](https://github.com/damidirad/Think_QE_IR2/blob/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results/difficulty_group_summary.csv)

**Round gains and help/hurt rates**

| difficulty | observations | mean_r0_r1 | mean_r1_r2 | mean_r2_r3 | r2_help_pct | r2_hurt_pct | r3_help_pct | r3_hurt_pct | mean_final_improvement | unique_queries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zero | 1362 | 0.146199 | 0.036239 | 0.005731 | 24.375918 | 7.195301 | 15.932452 | 10.279001 | 0.188170 | 454 |
| Low | 297 | 0.190486 | 0.025014 | 0.002826 | 42.760943 | 23.569024 | 27.609428 | 25.589226 | 0.218326 | 99 |
| Medium | 282 | 0.218482 | 0.010053 | -0.003752 | 32.624113 | 24.822695 | 21.276596 | 24.468085 | 0.224782 | 94 |
| High | 306 | 0.052598 | -0.012084 | -0.006213 | 22.222222 | 21.895425 | 14.379085 | 18.300654 | 0.034300 | 102 |

[Branch CSV](https://github.com/damidirad/Think_QE_IR2/blob/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results/round_difficulty_summary.csv)

**Oracle round gains**

| difficulty | observations | mean_bm25 | mean_r3 | mean_oracle | mean_gain_vs_r3 | mean_gain_vs_bm25 |
| --- | --- | --- | --- | --- | --- | --- |
| Zero | 1362 | 0.000000 | 0.188170 | 0.204678 | 0.016508 | 0.204678 |
| Low | 297 | 0.162727 | 0.381054 | 0.425031 | 0.043977 | 0.262303 |
| Medium | 282 | 0.366755 | 0.591538 | 0.653715 | 0.062177 | 0.286959 |
| High | 306 | 0.770083 | 0.804384 | 0.880529 | 0.076145 | 0.110445 |

[Branch CSV](https://github.com/damidirad/Think_QE_IR2/blob/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results/optimal_round_oracle_summary.csv)

[Full query-by-seed CSV with 2,247 rows](https://github.com/damidirad/Think_QE_IR2/blob/352b8303d9875a4a5430c53b7eb4bd2cd8d8a9e8/analysis/query_difficulty/results/query_difficulty_bright.csv)

<details>
<summary>All 2,247 BRIGHT query-by-seed observations</summary>

| domain | seed | query_id | query_length | bm25_ndcg10 | aug1_ndcg10 | aug2_ndcg10 | aug3_ndcg10 | improvement | outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| biology | 0 | 0 | 91 | 0.0 | 0.3392 | 0.3392 | 0.3392 | 0.3392 | win |
| biology | 0 | 1 | 59 | 0.0 | 0.6238 | 0.6238 | 0.5842 | 0.5842 | win |
| biology | 0 | 2 | 47 | 0.0 | 0.3422 | 0.4539 | 0.3422 | 0.3422 | win |
| biology | 0 | 3 | 137 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 0 | 4 | 52 | 0.4162 | 1.0 | 0.9675 | 0.9675 | 0.5513 | win |
| biology | 0 | 5 | 27 | 0.2463 | 0.4415 | 0.4415 | 0.4415 | 0.1952 | win |
| biology | 0 | 6 | 27 | 0.0 | 0.5326 | 0.5638 | 0.6422 | 0.6422 | win |
| biology | 0 | 7 | 20 | 0.6714 | 0.7039 | 0.7654 | 0.7039 | 0.03249999999999997 | win |
| biology | 0 | 8 | 204 | 0.0 | 0.1934 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 9 | 232 | 0.0 | 0.0955 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 10 | 104 | 0.7654 | 0.7654 | 0.7654 | 0.7654 | 0.0 | tie |
| biology | 0 | 11 | 15 | 0.1696 | 0.46 | 0.4704 | 0.4852 | 0.3156 | win |
| biology | 0 | 12 | 50 | 0.0 | 0.1952 | 0.7095 | 0.6805 | 0.6805 | win |
| biology | 0 | 13 | 198 | 0.5326 | 0.8643 | 0.9266 | 0.9266 | 0.394 | win |
| biology | 0 | 14 | 129 | 0.0 | 0.7033 | 0.8032 | 0.8032 | 0.8032 | win |
| biology | 0 | 15 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 16 | 43 | 0.0 | 0.4307 | 0.5 | 0.3869 | 0.3869 | win |
| biology | 0 | 17 | 90 | 0.282 | 0.7751 | 0.7619 | 0.7526 | 0.4706000000000001 | win |
| biology | 0 | 18 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 19 | 76 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| biology | 0 | 20 | 13 | 0.7227 | 0.6992 | 0.7973 | 0.9435 | 0.2208 | win |
| biology | 0 | 21 | 40 | 0.308 | 0.8922 | 0.9833 | 0.9797 | 0.6717 | win |
| biology | 0 | 22 | 40 | 0.0 | 0.6131 | 0.7904 | 0.6131 | 0.6131 | win |
| biology | 0 | 23 | 53 | 0.0 | 0.5774 | 0.5148 | 0.4913 | 0.4913 | win |
| biology | 0 | 24 | 97 | 0.1357 | 0.0 | 0.0 | 0.0 | -0.1357 | loss |
| biology | 0 | 25 | 75 | 0.0 | 0.8509 | 0.8551 | 0.8551 | 0.8551 | win |
| biology | 0 | 26 | 66 | 0.3562 | 1.0 | 1.0 | 1.0 | 0.6437999999999999 | win |
| biology | 0 | 27 | 21 | 0.1952 | 0.3904 | 0.3904 | 0.3904 | 0.1952 | win |
| biology | 0 | 28 | 66 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 0 | 29 | 405 | 0.3066 | 0.6131 | 0.6131 | 0.6131 | 0.3065 | win |
| biology | 0 | 30 | 27 | 0.3901 | 0.692 | 0.7409 | 0.7409 | 0.3508 | win |
| biology | 0 | 31 | 40 | 0.1672 | 0.2961 | 0.4693 | 0.6049 | 0.4377 | win |
| biology | 0 | 32 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 33 | 78 | 0.0 | 0.378 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 34 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 35 | 60 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| biology | 0 | 36 | 66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 37 | 111 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 38 | 35 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| biology | 0 | 39 | 142 | 0.0 | 0.7977 | 0.6131 | 0.6131 | 0.6131 | win |
| biology | 0 | 40 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 41 | 173 | 0.6105 | 0.6508 | 0.6714 | 0.6364 | 0.025899999999999923 | win |
| biology | 0 | 42 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 43 | 43 | 0.0 | 0.1357 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 44 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 45 | 79 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 46 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 47 | 87 | 0.0 | 0.4162 | 0.4018 | 0.4018 | 0.4018 | win |
| biology | 0 | 48 | 59 | 0.0 | 0.2021 | 0.2346 | 0.4693 | 0.4693 | win |
| biology | 0 | 49 | 106 | 0.0 | 0.3066 | 0.6241 | 0.6241 | 0.6241 | win |
| biology | 0 | 50 | 140 | 0.0 | 0.1175 | 0.1952 | 0.1681 | 0.1681 | win |
| biology | 0 | 51 | 112 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 52 | 155 | 0.3172 | 0.338 | 0.4649 | 0.4792 | 0.16200000000000003 | win |
| biology | 0 | 53 | 39 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 54 | 39 | 0.5249 | 1.0 | 0.9675 | 0.6979 | 0.17299999999999993 | win |
| biology | 0 | 55 | 79 | 0.0 | 0.4967 | 0.6183 | 1.0 | 1.0 | win |
| biology | 0 | 56 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 57 | 92 | 0.2463 | 0.5319 | 0.5319 | 0.5319 | 0.2856000000000001 | win |
| biology | 0 | 58 | 104 | 0.3911 | 0.7654 | 0.7654 | 0.7654 | 0.37429999999999997 | win |
| biology | 0 | 59 | 90 | 0.0 | 0.8503 | 0.9197 | 0.9197 | 0.9197 | win |
| biology | 0 | 60 | 89 | 0.0 | 0.0 | 0.1357 | 0.1357 | 0.1357 | win |
| biology | 0 | 61 | 117 | 0.2463 | 0.8319 | 0.8319 | 0.8319 | 0.5856 | win |
| biology | 0 | 62 | 300 | 0.4693 | 0.7039 | 0.9325 | 0.9675 | 0.49820000000000003 | win |
| biology | 0 | 63 | 82 | 0.0 | 0.1301 | 0.1391 | 0.1952 | 0.1952 | win |
| biology | 0 | 64 | 43 | 0.0 | 0.1846 | 0.3707 | 0.4416 | 0.4416 | win |
| biology | 0 | 65 | 102 | 0.3026 | 0.5414 | 0.4197 | 0.4197 | 0.11710000000000004 | win |
| biology | 0 | 66 | 87 | 0.0979 | 0.0 | 0.0 | 0.0 | -0.0979 | loss |
| biology | 0 | 67 | 32 | 0.0 | 0.3633 | 0.928 | 1.0 | 1.0 | win |
| biology | 0 | 68 | 243 | 0.0 | 0.5148 | 0.7973 | 0.6992 | 0.6992 | win |
| biology | 0 | 69 | 57 | 0.1681 | 0.1952 | 0.2463 | 0.2463 | 0.07819999999999999 | win |
| biology | 0 | 70 | 152 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 71 | 134 | 0.1301 | 0.3904 | 0.3904 | 0.3904 | 0.26030000000000003 | win |
| biology | 0 | 72 | 115 | 0.6173 | 0.8669 | 0.8701 | 0.8701 | 0.2528 | win |
| biology | 0 | 73 | 248 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 74 | 99 | 0.3854 | 0.5414 | 0.5585 | 0.5414 | 0.15599999999999997 | win |
| biology | 0 | 75 | 102 | 0.0 | 0.2346 | 0.5307 | 0.4367 | 0.4367 | win |
| biology | 0 | 76 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 77 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 78 | 225 | 0.6508 | 0.9218 | 1.0 | 1.0 | 0.34919999999999995 | win |
| biology | 0 | 79 | 125 | 0.0 | 0.3392 | 0.46 | 0.4704 | 0.4704 | win |
| biology | 0 | 80 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 81 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 82 | 40 | 0.0 | 0.0 | 0.0 | 0.2044 | 0.2044 | win |
| biology | 0 | 83 | 68 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 0 | 84 | 77 | 0.3904 | 0.1952 | 0.1952 | 0.1952 | -0.1952 | loss |
| biology | 0 | 85 | 35 | 0.0 | 0.0 | 0.3869 | 0.3869 | 0.3869 | win |
| biology | 0 | 86 | 199 | 0.6448 | 0.6448 | 0.6448 | 0.6448 | 0.0 | tie |
| biology | 0 | 87 | 74 | 0.0 | 0.3869 | 0.3869 | 0.3869 | 0.3869 | win |
| biology | 0 | 88 | 74 | 0.2961 | 0.4693 | 0.6105 | 0.4693 | 0.17320000000000002 | win |
| biology | 0 | 89 | 79 | 0.1672 | 0.5307 | 0.4982 | 0.4982 | 0.33099999999999996 | win |
| biology | 0 | 90 | 41 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 91 | 76 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 92 | 113 | 0.3066 | 1.0 | 1.0 | 1.0 | 0.6934 | win |
| biology | 0 | 93 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 94 | 61 | 0.3904 | 0.9829 | 0.9709 | 0.8048 | 0.41439999999999994 | win |
| biology | 0 | 95 | 74 | 0.5641 | 1.0 | 1.0 | 1.0 | 0.43589999999999995 | win |
| biology | 0 | 96 | 218 | 0.2184 | 0.7977 | 0.7977 | 0.7904 | 0.572 | win |
| biology | 0 | 97 | 57 | 0.6934 | 1.0 | 1.0 | 1.0 | 0.3066 | win |
| biology | 0 | 98 | 21 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 99 | 64 | 0.1413 | 0.9469 | 0.9469 | 0.9469 | 0.8056 | win |
| biology | 0 | 100 | 89 | 0.525 | 0.6934 | 0.6934 | 0.6934 | 0.1684 | win |
| biology | 0 | 101 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 0 | 102 | 138 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 0 | 91 | 0.0 | 0.1696 | 0.3392 | 0.3392 | 0.3392 | win |
| biology | 1 | 1 | 59 | 0.0 | 0.5944 | 0.5617 | 0.6013 | 0.6013 | win |
| biology | 1 | 2 | 47 | 0.0 | 0.0 | 0.0875 | 0.1009 | 0.1009 | win |
| biology | 1 | 3 | 137 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 1 | 4 | 52 | 0.4162 | 0.9675 | 0.9675 | 1.0 | 0.5838 | win |
| biology | 1 | 5 | 27 | 0.2463 | 0.4415 | 0.4415 | 0.4415 | 0.1952 | win |
| biology | 1 | 6 | 27 | 0.0 | 0.6236 | 0.6962 | 0.7223 | 0.7223 | win |
| biology | 1 | 7 | 20 | 0.6714 | 0.7039 | 0.7039 | 0.7039 | 0.03249999999999997 | win |
| biology | 1 | 8 | 204 | 0.0 | 0.1846 | 0.2372 | 0.3066 | 0.3066 | win |
| biology | 1 | 9 | 232 | 0.0 | 0.1009 | 0.0955 | 0.0911 | 0.0911 | win |
| biology | 1 | 10 | 104 | 0.7654 | 0.7654 | 0.7654 | 0.7654 | 0.0 | tie |
| biology | 1 | 11 | 15 | 0.1696 | 0.4704 | 0.5087 | 0.5087 | 0.33910000000000007 | win |
| biology | 1 | 12 | 50 | 0.0 | 0.7246 | 0.7366 | 0.7246 | 0.7246 | win |
| biology | 1 | 13 | 198 | 0.5326 | 0.863 | 0.9149 | 0.858 | 0.3254 | win |
| biology | 1 | 14 | 129 | 0.0 | 0.7827 | 0.7715 | 0.6837 | 0.6837 | win |
| biology | 1 | 15 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 16 | 43 | 0.0 | 0.4307 | 0.5 | 0.3869 | 0.3869 | win |
| biology | 1 | 17 | 90 | 0.282 | 0.7403 | 0.7457 | 0.7526 | 0.4706000000000001 | win |
| biology | 1 | 18 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 19 | 76 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| biology | 1 | 20 | 13 | 0.7227 | 0.7227 | 0.6992 | 0.6992 | -0.023499999999999965 | loss |
| biology | 1 | 21 | 40 | 0.308 | 0.9784 | 0.9833 | 0.9833 | 0.6753 | win |
| biology | 1 | 22 | 40 | 0.0 | 0.7904 | 0.7904 | 0.8066 | 0.8066 | win |
| biology | 1 | 23 | 53 | 0.0 | 0.2669 | 0.5267 | 0.4469 | 0.4469 | win |
| biology | 1 | 24 | 97 | 0.1357 | 0.0 | 0.1564 | 0.2769 | 0.1412 | win |
| biology | 1 | 25 | 75 | 0.0 | 0.8421 | 0.8447 | 0.8447 | 0.8447 | win |
| biology | 1 | 26 | 66 | 0.3562 | 1.0 | 1.0 | 1.0 | 0.6437999999999999 | win |
| biology | 1 | 27 | 21 | 0.1952 | 0.2463 | 0.3904 | 0.3904 | 0.1952 | win |
| biology | 1 | 28 | 66 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 1 | 29 | 405 | 0.3066 | 0.6131 | 0.6131 | 0.3869 | 0.08030000000000004 | win |
| biology | 1 | 30 | 27 | 0.3901 | 0.876 | 0.8922 | 0.8829 | 0.4928 | win |
| biology | 1 | 31 | 40 | 0.1672 | 0.2961 | 0.4693 | 0.4693 | 0.30210000000000004 | win |
| biology | 1 | 32 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 33 | 78 | 0.0 | 0.0 | 0.1934 | 0.2044 | 0.2044 | win |
| biology | 1 | 34 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 35 | 60 | 0.0 | 0.3981 | 1.0 | 1.0 | 1.0 | win |
| biology | 1 | 36 | 66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 37 | 111 | 0.0 | 0.8503 | 1.0 | 1.0 | 1.0 | win |
| biology | 1 | 38 | 35 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| biology | 1 | 39 | 142 | 0.0 | 0.5803 | 1.0 | 1.0 | 1.0 | win |
| biology | 1 | 40 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 41 | 173 | 0.6105 | 0.7039 | 0.7039 | 0.7039 | 0.09339999999999993 | win |
| biology | 1 | 42 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 43 | 43 | 0.0 | 0.2021 | 0.3434 | 0.3693 | 0.3693 | win |
| biology | 1 | 44 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 45 | 79 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 46 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 47 | 87 | 0.0 | 0.3759 | 0.4162 | 0.4018 | 0.4018 | win |
| biology | 1 | 48 | 59 | 0.0 | 0.2021 | 0.6364 | 0.6364 | 0.6364 | win |
| biology | 1 | 49 | 106 | 0.0 | 0.3066 | 0.5438 | 0.6241 | 0.6241 | win |
| biology | 1 | 50 | 140 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 51 | 112 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 52 | 155 | 0.3172 | 0.3434 | 0.1672 | 0.1564 | -0.16079999999999997 | loss |
| biology | 1 | 53 | 39 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 54 | 39 | 0.5249 | 1.0 | 1.0 | 1.0 | 0.47509999999999997 | win |
| biology | 1 | 55 | 79 | 0.0 | 0.8529 | 1.0 | 1.0 | 1.0 | win |
| biology | 1 | 56 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 57 | 92 | 0.2463 | 0.5273 | 0.5273 | 0.5273 | 0.281 | win |
| biology | 1 | 58 | 104 | 0.3911 | 0.7654 | 0.7654 | 0.7654 | 0.37429999999999997 | win |
| biology | 1 | 59 | 90 | 0.0 | 0.8316 | 0.9197 | 0.9197 | 0.9197 | win |
| biology | 1 | 60 | 89 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 61 | 117 | 0.2463 | 0.8319 | 0.8319 | 0.8319 | 0.5856 | win |
| biology | 1 | 62 | 300 | 0.4693 | 0.6257 | 0.6797 | 0.8711 | 0.4018 | win |
| biology | 1 | 63 | 82 | 0.0 | 0.0 | 0.1391 | 0.1681 | 0.1681 | win |
| biology | 1 | 64 | 43 | 0.0 | 0.0 | 0.2044 | 0.4144 | 0.4144 | win |
| biology | 1 | 65 | 102 | 0.3026 | 0.4329 | 0.4035 | 0.4035 | 0.10090000000000005 | win |
| biology | 1 | 66 | 87 | 0.0979 | 0.0 | 0.0 | 0.0 | -0.0979 | loss |
| biology | 1 | 67 | 32 | 0.0 | 0.1391 | 0.5102 | 0.7537 | 0.7537 | win |
| biology | 1 | 68 | 243 | 0.0 | 0.5087 | 0.6992 | 0.7227 | 0.7227 | win |
| biology | 1 | 69 | 57 | 0.1681 | 0.1681 | 0.1681 | 0.1681 | 0.0 | tie |
| biology | 1 | 70 | 152 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 71 | 134 | 0.1301 | 0.2463 | 0.3904 | 0.3904 | 0.26030000000000003 | win |
| biology | 1 | 72 | 115 | 0.6173 | 0.8669 | 0.8701 | 0.8701 | 0.2528 | win |
| biology | 1 | 73 | 248 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 74 | 99 | 0.3854 | 0.5856 | 0.5414 | 0.5585 | 0.17309999999999998 | win |
| biology | 1 | 75 | 102 | 0.0 | 0.1815 | 0.1564 | 0.148 | 0.148 | win |
| biology | 1 | 76 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 77 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 78 | 225 | 0.6508 | 0.9134 | 0.9675 | 1.0 | 0.34919999999999995 | win |
| biology | 1 | 79 | 125 | 0.0 | 0.4852 | 0.4852 | 0.3392 | 0.3392 | win |
| biology | 1 | 80 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 81 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 82 | 40 | 0.0 | 0.1934 | 0.2044 | 0.0 | 0.0 | tie |
| biology | 1 | 83 | 68 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 1 | 84 | 77 | 0.3904 | 0.1952 | 0.1952 | 0.1952 | -0.1952 | loss |
| biology | 1 | 85 | 35 | 0.0 | 0.0 | 0.0 | 0.4228 | 0.4228 | win |
| biology | 1 | 86 | 199 | 0.6448 | 0.6448 | 0.7359 | 0.7457 | 0.10089999999999999 | win |
| biology | 1 | 87 | 74 | 0.0 | 0.2184 | 0.1772 | 0.1934 | 0.1934 | win |
| biology | 1 | 88 | 74 | 0.2961 | 0.6364 | 0.6364 | 0.4693 | 0.17320000000000002 | win |
| biology | 1 | 89 | 79 | 0.1672 | 0.7039 | 0.5307 | 0.4776 | 0.3104 | win |
| biology | 1 | 90 | 41 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 91 | 76 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 92 | 113 | 0.3066 | 1.0 | 1.0 | 1.0 | 0.6934 | win |
| biology | 1 | 93 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 94 | 61 | 0.3904 | 0.7537 | 0.8319 | 0.8319 | 0.44149999999999995 | win |
| biology | 1 | 95 | 74 | 0.5641 | 1.0 | 1.0 | 1.0 | 0.43589999999999995 | win |
| biology | 1 | 96 | 218 | 0.2184 | 0.8066 | 0.7904 | 0.6131 | 0.39469999999999994 | win |
| biology | 1 | 97 | 57 | 0.6934 | 1.0 | 1.0 | 1.0 | 0.3066 | win |
| biology | 1 | 98 | 21 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 99 | 64 | 0.1413 | 0.9325 | 0.9469 | 0.9469 | 0.8056 | win |
| biology | 1 | 100 | 89 | 0.525 | 0.6934 | 0.6934 | 0.6934 | 0.1684 | win |
| biology | 1 | 101 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 1 | 102 | 138 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 0 | 91 | 0.0 | 0.1312 | 0.214 | 0.3392 | 0.3392 | win |
| biology | 2 | 1 | 59 | 0.0 | 0.5151 | 0.5944 | 0.6013 | 0.6013 | win |
| biology | 2 | 2 | 47 | 0.0 | 0.3212 | 0.2816 | 0.1866 | 0.1866 | win |
| biology | 2 | 3 | 137 | 1.0 | 0.9197 | 1.0 | 1.0 | 0.0 | tie |
| biology | 2 | 4 | 52 | 0.4162 | 0.906 | 0.906 | 0.9675 | 0.5513 | win |
| biology | 2 | 5 | 27 | 0.2463 | 0.5543 | 0.4415 | 0.4415 | 0.1952 | win |
| biology | 2 | 6 | 27 | 0.0 | 0.1737 | 0.6422 | 0.6372 | 0.6372 | win |
| biology | 2 | 7 | 20 | 0.6714 | 0.7654 | 0.7039 | 0.7039 | 0.03249999999999997 | win |
| biology | 2 | 8 | 204 | 0.0 | 0.0 | 0.1772 | 0.2184 | 0.2184 | win |
| biology | 2 | 9 | 232 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 10 | 104 | 0.7654 | 0.7654 | 0.7654 | 0.7654 | 0.0 | tie |
| biology | 2 | 11 | 15 | 0.1696 | 0.4704 | 0.4852 | 0.4704 | 0.30079999999999996 | win |
| biology | 2 | 12 | 50 | 0.0 | 0.5364 | 0.7366 | 0.6715 | 0.6715 | win |
| biology | 2 | 13 | 198 | 0.5326 | 0.8572 | 0.8572 | 0.8572 | 0.3246 | win |
| biology | 2 | 14 | 129 | 0.0 | 0.7827 | 0.8582 | 0.8582 | 0.8582 | win |
| biology | 2 | 15 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 16 | 43 | 0.0 | 0.5 | 0.5 | 0.5 | 0.5 | win |
| biology | 2 | 17 | 90 | 0.282 | 0.7526 | 0.7526 | 0.7403 | 0.4583 | win |
| biology | 2 | 18 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 19 | 76 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| biology | 2 | 20 | 13 | 0.7227 | 0.674 | 0.7824 | 0.9435 | 0.2208 | win |
| biology | 2 | 21 | 40 | 0.308 | 0.8922 | 0.8922 | 0.8922 | 0.5842 | win |
| biology | 2 | 22 | 40 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| biology | 2 | 23 | 53 | 0.0 | 0.4857 | 0.5947 | 0.6065 | 0.6065 | win |
| biology | 2 | 24 | 97 | 0.1357 | 0.0 | 0.1413 | 0.3172 | 0.1815 | win |
| biology | 2 | 25 | 75 | 0.0 | 0.8447 | 0.8509 | 0.8551 | 0.8551 | win |
| biology | 2 | 26 | 66 | 0.3562 | 1.0 | 1.0 | 1.0 | 0.6437999999999999 | win |
| biology | 2 | 27 | 21 | 0.1952 | 0.3904 | 0.3904 | 0.3904 | 0.1952 | win |
| biology | 2 | 28 | 66 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 2 | 29 | 405 | 0.3066 | 0.6131 | 0.3869 | 0.3869 | 0.08030000000000004 | win |
| biology | 2 | 30 | 27 | 0.3901 | 0.8494 | 0.8191 | 0.853 | 0.4629 | win |
| biology | 2 | 31 | 40 | 0.1672 | 0.4317 | 0.4693 | 0.4693 | 0.30210000000000004 | win |
| biology | 2 | 32 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 33 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 34 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 35 | 60 | 0.0 | 0.8535 | 1.0 | 1.0 | 1.0 | win |
| biology | 2 | 36 | 66 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| biology | 2 | 37 | 111 | 0.0 | 0.2372 | 1.0 | 1.0 | 1.0 | win |
| biology | 2 | 38 | 35 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| biology | 2 | 39 | 142 | 0.0 | 0.3066 | 0.6131 | 0.6131 | 0.6131 | win |
| biology | 2 | 40 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 41 | 173 | 0.6105 | 0.7039 | 0.7039 | 0.7039 | 0.09339999999999993 | win |
| biology | 2 | 42 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 43 | 43 | 0.0 | 0.4441 | 0.6508 | 0.7039 | 0.7039 | win |
| biology | 2 | 44 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 45 | 79 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 46 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 47 | 87 | 0.0 | 0.3759 | 0.4162 | 0.4162 | 0.4162 | win |
| biology | 2 | 48 | 59 | 0.0 | 0.6257 | 0.7989 | 0.8278 | 0.8278 | win |
| biology | 2 | 49 | 106 | 0.0 | 0.5438 | 0.6241 | 0.5 | 0.5 | win |
| biology | 2 | 50 | 140 | 0.0 | 0.1175 | 0.1391 | 0.1952 | 0.1952 | win |
| biology | 2 | 51 | 112 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 52 | 155 | 0.3172 | 0.3703 | 0.3152 | 0.2021 | -0.11509999999999998 | loss |
| biology | 2 | 53 | 39 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 54 | 39 | 0.5249 | 1.0 | 1.0 | 0.9675 | 0.4426 | win |
| biology | 2 | 55 | 79 | 0.0 | 0.479 | 0.6183 | 0.9675 | 0.9675 | win |
| biology | 2 | 56 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 57 | 92 | 0.2463 | 0.5102 | 0.5102 | 0.5102 | 0.2639 | win |
| biology | 2 | 58 | 104 | 0.3911 | 0.7039 | 0.7654 | 0.7654 | 0.37429999999999997 | win |
| biology | 2 | 59 | 90 | 0.0 | 0.8316 | 0.9197 | 0.9197 | 0.9197 | win |
| biology | 2 | 60 | 89 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 61 | 117 | 0.2463 | 0.8319 | 0.8319 | 0.8319 | 0.5856 | win |
| biology | 2 | 62 | 300 | 0.4693 | 0.8855 | 0.9675 | 0.8855 | 0.41619999999999996 | win |
| biology | 2 | 63 | 82 | 0.0 | 0.1681 | 0.1681 | 0.1681 | 0.1681 | win |
| biology | 2 | 64 | 43 | 0.0 | 0.2372 | 0.4685 | 0.4825 | 0.4825 | win |
| biology | 2 | 65 | 102 | 0.3026 | 0.4539 | 0.4539 | 0.4197 | 0.11710000000000004 | win |
| biology | 2 | 66 | 87 | 0.0979 | 0.0798 | 0.0 | 0.0731 | -0.024800000000000003 | loss |
| biology | 2 | 67 | 32 | 0.0 | 0.9558 | 1.0 | 0.9829 | 0.9829 | win |
| biology | 2 | 68 | 243 | 0.0 | 0.6548 | 0.8358 | 0.8435 | 0.8435 | win |
| biology | 2 | 69 | 57 | 0.1681 | 0.1952 | 0.2463 | 0.2463 | 0.07819999999999999 | win |
| biology | 2 | 70 | 152 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 71 | 134 | 0.1301 | 0.3904 | 0.3904 | 0.3904 | 0.26030000000000003 | win |
| biology | 2 | 72 | 115 | 0.6173 | 0.8701 | 0.8701 | 0.8701 | 0.2528 | win |
| biology | 2 | 73 | 248 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 74 | 99 | 0.3854 | 0.3695 | 0.5585 | 0.5585 | 0.17309999999999998 | win |
| biology | 2 | 75 | 102 | 0.0 | 0.1815 | 0.148 | 0.1357 | 0.1357 | win |
| biology | 2 | 76 | 63 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 77 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 78 | 225 | 0.6508 | 0.9066 | 0.9469 | 0.9218 | 0.2709999999999999 | win |
| biology | 2 | 79 | 125 | 0.0 | 0.4413 | 0.4704 | 0.5087 | 0.5087 | win |
| biology | 2 | 80 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 81 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 82 | 40 | 0.0 | 0.0 | 0.0 | 0.1846 | 0.1846 | win |
| biology | 2 | 83 | 68 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| biology | 2 | 84 | 77 | 0.3904 | 0.1952 | 0.1952 | 0.1952 | -0.1952 | loss |
| biology | 2 | 85 | 35 | 0.0 | 0.3066 | 0.3066 | 0.2372 | 0.2372 | win |
| biology | 2 | 86 | 199 | 0.6448 | 0.876 | 0.7526 | 0.7751 | 0.13029999999999997 | win |
| biology | 2 | 87 | 74 | 0.0 | 0.2372 | 0.2372 | 0.2641 | 0.2641 | win |
| biology | 2 | 88 | 74 | 0.2961 | 0.4693 | 0.4693 | 0.4693 | 0.17320000000000002 | win |
| biology | 2 | 89 | 79 | 0.1672 | 0.4982 | 0.5307 | 0.5307 | 0.36349999999999993 | win |
| biology | 2 | 90 | 41 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 91 | 76 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 92 | 113 | 0.3066 | 1.0 | 1.0 | 0.3066 | 0.0 | tie |
| biology | 2 | 93 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 94 | 61 | 0.3904 | 0.9829 | 0.9709 | 0.955 | 0.5646 | win |
| biology | 2 | 95 | 74 | 0.5641 | 1.0 | 1.0 | 1.0 | 0.43589999999999995 | win |
| biology | 2 | 96 | 218 | 0.2184 | 0.6131 | 0.7904 | 0.7904 | 0.572 | win |
| biology | 2 | 97 | 57 | 0.6934 | 1.0 | 1.0 | 1.0 | 0.3066 | win |
| biology | 2 | 98 | 21 | 0.0 | 0.1934 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 99 | 64 | 0.1413 | 0.9469 | 0.9469 | 0.9469 | 0.8056 | win |
| biology | 2 | 100 | 89 | 0.525 | 0.3869 | 0.3869 | 0.1846 | -0.34040000000000004 | loss |
| biology | 2 | 101 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| biology | 2 | 102 | 138 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 0 | 89 | 0.2372 | 0.8772 | 0.8772 | 0.6241 | 0.3869 | win |
| earth_science | 0 | 1 | 67 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 0 | 2 | 46 | 0.0 | 0.7539 | 0.6788 | 0.6788 | 0.6788 | win |
| earth_science | 0 | 3 | 68 | 0.6131 | 0.3869 | 0.3869 | 0.3066 | -0.3065 | loss |
| earth_science | 0 | 4 | 63 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| earth_science | 0 | 5 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 6 | 141 | 0.4982 | 0.4982 | 0.4982 | 0.4982 | 0.0 | tie |
| earth_science | 0 | 7 | 83 | 0.2184 | 0.6509 | 0.8772 | 0.8772 | 0.6587999999999999 | win |
| earth_science | 0 | 8 | 68 | 0.0 | 0.3562 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 0 | 9 | 120 | 0.3026 | 0.4989 | 0.4909 | 0.4989 | 0.19630000000000003 | win |
| earth_science | 0 | 10 | 40 | 0.0 | 0.366 | 0.2782 | 0.2743 | 0.2743 | win |
| earth_science | 0 | 11 | 181 | 0.2463 | 0.3638 | 0.2463 | 0.3904 | 0.14410000000000003 | win |
| earth_science | 0 | 12 | 77 | 0.2249 | 0.3965 | 0.3749 | 0.3749 | 0.15000000000000002 | win |
| earth_science | 0 | 13 | 68 | 0.2201 | 0.4888 | 0.3938 | 0.3301 | 0.11000000000000001 | win |
| earth_science | 0 | 14 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 15 | 56 | 0.5585 | 0.7668 | 0.7668 | 0.7757 | 0.21719999999999995 | win |
| earth_science | 0 | 16 | 106 | 0.0 | 0.6489 | 0.7859 | 0.7156 | 0.7156 | win |
| earth_science | 0 | 17 | 28 | 0.0 | 0.8701 | 0.9337 | 0.9306 | 0.9306 | win |
| earth_science | 0 | 18 | 111 | 0.559 | 0.9709 | 0.9709 | 0.9709 | 0.41189999999999993 | win |
| earth_science | 0 | 19 | 64 | 0.6021 | 0.8551 | 0.8509 | 0.923 | 0.3209000000000001 | win |
| earth_science | 0 | 20 | 132 | 0.8268 | 0.5599 | 0.5631 | 0.5959 | -0.2309 | loss |
| earth_science | 0 | 21 | 32 | 0.0 | 0.0 | 0.0955 | 0.1171 | 0.1171 | win |
| earth_science | 0 | 22 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 23 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 24 | 80 | 0.2529 | 0.6377 | 0.5395 | 0.6049 | 0.352 | win |
| earth_science | 0 | 25 | 30 | 0.1447 | 0.7792 | 0.8486 | 0.863 | 0.7182999999999999 | win |
| earth_science | 0 | 26 | 61 | 0.2048 | 0.5174 | 0.4537 | 0.4537 | 0.24889999999999998 | win |
| earth_science | 0 | 27 | 115 | 0.6579 | 0.8604 | 0.8007 | 0.8007 | 0.14279999999999993 | win |
| earth_science | 0 | 28 | 93 | 0.0851 | 0.3527 | 0.3757 | 0.4073 | 0.3222 | win |
| earth_science | 0 | 29 | 58 | 0.0 | 0.8007 | 0.8007 | 0.8669 | 0.8669 | win |
| earth_science | 0 | 30 | 74 | 0.3317 | 0.4288 | 0.6524 | 0.6688 | 0.33709999999999996 | win |
| earth_science | 0 | 31 | 83 | 0.1909 | 0.7193 | 0.5846 | 0.4935 | 0.3026 | win |
| earth_science | 0 | 32 | 52 | 0.0 | 0.2719 | 0.0851 | 0.0636 | 0.0636 | win |
| earth_science | 0 | 33 | 78 | 0.3109 | 0.9951 | 0.9888 | 1.0 | 0.6891 | win |
| earth_science | 0 | 34 | 53 | 0.148 | 0.1672 | 0.2346 | 0.1815 | 0.0335 | win |
| earth_science | 0 | 35 | 70 | 0.5836 | 0.6555 | 0.6154 | 0.6555 | 0.07189999999999996 | win |
| earth_science | 0 | 36 | 34 | 0.1846 | 0.3066 | 0.3869 | 0.3066 | 0.122 | win |
| earth_science | 0 | 37 | 54 | 0.1396 | 0.3301 | 0.4252 | 0.4226 | 0.283 | win |
| earth_science | 0 | 38 | 15 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 39 | 75 | 0.9197 | 1.0 | 0.9197 | 0.9197 | 0.0 | tie |
| earth_science | 0 | 40 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 41 | 158 | 0.2044 | 0.3869 | 0.3869 | 0.3869 | 0.18250000000000002 | win |
| earth_science | 0 | 42 | 48 | 0.0 | 0.3869 | 0.3869 | 0.3562 | 0.3562 | win |
| earth_science | 0 | 43 | 66 | 0.3066 | 1.0 | 1.0 | 1.0 | 0.6934 | win |
| earth_science | 0 | 44 | 65 | 0.0 | 0.2044 | 0.2044 | 0.4144 | 0.4144 | win |
| earth_science | 0 | 45 | 98 | 0.1909 | 0.3026 | 0.3026 | 0.3026 | 0.1117 | win |
| earth_science | 0 | 46 | 78 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| earth_science | 0 | 47 | 60 | 0.6754 | 0.8539 | 0.8435 | 0.8435 | 0.16810000000000003 | win |
| earth_science | 0 | 48 | 257 | 0.0 | 0.5438 | 0.6509 | 0.6509 | 0.6509 | win |
| earth_science | 0 | 49 | 85 | 0.2891 | 0.6309 | 0.6309 | 1.0 | 0.7109 | win |
| earth_science | 0 | 50 | 19 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 0 | 51 | 92 | 0.6934 | 0.6934 | 0.9197 | 0.9197 | 0.22629999999999995 | win |
| earth_science | 0 | 52 | 53 | 0.0 | 0.6309 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 0 | 53 | 55 | 0.3066 | 0.6131 | 0.6131 | 0.6131 | 0.3065 | win |
| earth_science | 0 | 54 | 67 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 0 | 55 | 28 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 56 | 24 | 0.214 | 0.6399 | 0.6548 | 0.6399 | 0.42590000000000006 | win |
| earth_science | 0 | 57 | 66 | 0.3619 | 0.4884 | 0.3839 | 0.395 | 0.03310000000000002 | win |
| earth_science | 0 | 58 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 59 | 63 | 0.6105 | 0.6173 | 0.6257 | 0.6364 | 0.025899999999999923 | win |
| earth_science | 0 | 60 | 17 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 0 | 61 | 231 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 62 | 61 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 0 | 63 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 64 | 178 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 65 | 142 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 0 | 66 | 31 | 0.3869 | 1.0 | 1.0 | 1.0 | 0.6131 | win |
| earth_science | 0 | 67 | 66 | 0.1232 | 0.151 | 0.1681 | 0.2856 | 0.16240000000000002 | win |
| earth_science | 0 | 68 | 28 | 0.0 | 0.4479 | 0.4704 | 0.3452 | 0.3452 | win |
| earth_science | 0 | 69 | 74 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| earth_science | 0 | 70 | 101 | 0.6068 | 0.5983 | 0.5983 | 0.5983 | -0.008499999999999952 | loss |
| earth_science | 0 | 71 | 112 | 0.7683 | 1.0 | 1.0 | 0.9896 | 0.22130000000000005 | win |
| earth_science | 0 | 72 | 36 | 0.8048 | 0.9829 | 1.0 | 1.0 | 0.19520000000000004 | win |
| earth_science | 0 | 73 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 74 | 72 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 0 | 75 | 80 | 0.8319 | 0.9439 | 0.928 | 0.9349 | 0.10299999999999998 | win |
| earth_science | 0 | 76 | 122 | 0.2346 | 0.906 | 0.906 | 0.906 | 0.6714 | win |
| earth_science | 0 | 77 | 33 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 78 | 62 | 0.5667 | 0.4342 | 0.4333 | 0.4253 | -0.14139999999999997 | loss |
| earth_science | 0 | 79 | 201 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 80 | 27 | 0.4104 | 0.4935 | 0.4935 | 0.4935 | 0.08310000000000001 | win |
| earth_science | 0 | 81 | 127 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 0 | 82 | 65 | 0.8316 | 0.8316 | 0.8503 | 1.0 | 0.1684 | win |
| earth_science | 0 | 83 | 64 | 0.34 | 0.9292 | 0.9292 | 0.9292 | 0.5892 | win |
| earth_science | 0 | 84 | 58 | 0.3333 | 0.3562 | 0.4307 | 0.4307 | 0.09740000000000004 | win |
| earth_science | 0 | 85 | 65 | 0.2749 | 0.1374 | 0.2749 | 0.1734 | -0.10149999999999998 | loss |
| earth_science | 0 | 86 | 51 | 0.0 | 0.3156 | 0.5531 | 0.5531 | 0.5531 | win |
| earth_science | 0 | 87 | 64 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 0 | 88 | 149 | 0.0 | 0.9829 | 0.9829 | 0.9829 | 0.9829 | win |
| earth_science | 0 | 89 | 270 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 90 | 35 | 0.6508 | 0.6257 | 0.6173 | 0.6257 | -0.02510000000000001 | loss |
| earth_science | 0 | 91 | 58 | 0.2346 | 0.6105 | 0.4693 | 0.4693 | 0.2347 | win |
| earth_science | 0 | 92 | 19 | 0.0 | 0.0795 | 0.0827 | 0.0979 | 0.0979 | win |
| earth_science | 0 | 93 | 93 | 0.2837 | 0.6039 | 0.5932 | 0.5932 | 0.30949999999999994 | win |
| earth_science | 0 | 94 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 95 | 86 | 0.0 | 0.151 | 0.2407 | 0.2476 | 0.2476 | win |
| earth_science | 0 | 96 | 57 | 0.0 | 0.6508 | 0.7039 | 0.7039 | 0.7039 | win |
| earth_science | 0 | 97 | 117 | 0.4693 | 0.7654 | 0.7654 | 0.7654 | 0.2961 | win |
| earth_science | 0 | 98 | 173 | 0.4966 | 1.0 | 0.8688 | 0.8688 | 0.37220000000000003 | win |
| earth_science | 0 | 99 | 198 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 100 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 101 | 66 | 1.0 | 0.6934 | 0.6934 | 0.9197 | -0.08030000000000004 | loss |
| earth_science | 0 | 102 | 37 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 103 | 208 | 0.1772 | 0.1934 | 0.2044 | 0.2184 | 0.041200000000000014 | win |
| earth_science | 0 | 104 | 79 | 0.6509 | 0.6934 | 0.6509 | 0.6241 | -0.026800000000000046 | loss |
| earth_science | 0 | 105 | 76 | 0.0 | 0.2961 | 0.2346 | 0.2961 | 0.2961 | win |
| earth_science | 0 | 106 | 38 | 0.3026 | 0.3026 | 0.3026 | 0.3026 | 0.0 | tie |
| earth_science | 0 | 107 | 84 | 0.4704 | 0.2826 | 0.2717 | 0.2717 | -0.1987 | loss |
| earth_science | 0 | 108 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 109 | 179 | 0.0 | 0.5912 | 0.606 | 0.606 | 0.606 | win |
| earth_science | 0 | 110 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 0 | 111 | 89 | 0.1772 | 0.6131 | 0.6131 | 0.6131 | 0.43589999999999995 | win |
| earth_science | 0 | 112 | 43 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 0 | 113 | 50 | 0.0 | 0.3539 | 0.5474 | 0.5638 | 0.5638 | win |
| earth_science | 0 | 114 | 75 | 0.1681 | 0.5273 | 0.5585 | 0.5414 | 0.37329999999999997 | win |
| earth_science | 0 | 115 | 143 | 0.6121 | 0.893 | 0.927 | 0.8123 | 0.20020000000000004 | win |
| earth_science | 1 | 0 | 89 | 0.2372 | 0.6509 | 0.8772 | 0.8772 | 0.64 | win |
| earth_science | 1 | 1 | 67 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 1 | 2 | 46 | 0.0 | 0.832 | 0.832 | 0.7184 | 0.7184 | win |
| earth_science | 1 | 3 | 68 | 0.6131 | 0.3869 | 0.3066 | 0.3066 | -0.3065 | loss |
| earth_science | 1 | 4 | 63 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| earth_science | 1 | 5 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 6 | 141 | 0.4982 | 0.4982 | 0.4982 | 0.4982 | 0.0 | tie |
| earth_science | 1 | 7 | 83 | 0.2184 | 0.8772 | 0.9197 | 0.8772 | 0.6587999999999999 | win |
| earth_science | 1 | 8 | 68 | 0.0 | 0.301 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 1 | 9 | 120 | 0.3026 | 0.2522 | 0.2522 | 0.4035 | 0.10090000000000005 | win |
| earth_science | 1 | 10 | 40 | 0.0 | 0.2048 | 0.2685 | 0.1952 | 0.1952 | win |
| earth_science | 1 | 11 | 181 | 0.2463 | 0.2463 | 0.2463 | 0.2463 | 0.0 | tie |
| earth_science | 1 | 12 | 77 | 0.2249 | 0.3872 | 0.3818 | 0.3749 | 0.15000000000000002 | win |
| earth_science | 1 | 13 | 68 | 0.2201 | 0.4153 | 0.3882 | 0.3882 | 0.1681 | win |
| earth_science | 1 | 14 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 15 | 56 | 0.5585 | 0.6367 | 0.7668 | 0.7668 | 0.20830000000000004 | win |
| earth_science | 1 | 16 | 106 | 0.0 | 0.5022 | 0.7273 | 0.7084 | 0.7084 | win |
| earth_science | 1 | 17 | 28 | 0.0 | 0.8643 | 0.8512 | 0.8416 | 0.8416 | win |
| earth_science | 1 | 18 | 111 | 0.559 | 0.9558 | 0.9439 | 0.962 | 0.4029999999999999 | win |
| earth_science | 1 | 19 | 64 | 0.6021 | 0.8551 | 0.8551 | 0.8551 | 0.253 | win |
| earth_science | 1 | 20 | 132 | 0.8268 | 0.5934 | 0.5581 | 0.5631 | -0.26369999999999993 | loss |
| earth_science | 1 | 21 | 32 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 22 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 23 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 24 | 80 | 0.2529 | 0.6488 | 0.6628 | 0.6582 | 0.4053 | win |
| earth_science | 1 | 25 | 30 | 0.1447 | 0.7116 | 0.7936 | 0.7846 | 0.6398999999999999 | win |
| earth_science | 1 | 26 | 61 | 0.2048 | 0.5174 | 0.52 | 0.5104 | 0.3056 | win |
| earth_science | 1 | 27 | 115 | 0.6579 | 0.6995 | 0.7156 | 0.7156 | 0.057699999999999974 | win |
| earth_science | 1 | 28 | 93 | 0.0851 | 0.684 | 0.5353 | 0.41 | 0.32489999999999997 | win |
| earth_science | 1 | 29 | 58 | 0.0 | 0.7917 | 0.8643 | 0.8669 | 0.8669 | win |
| earth_science | 1 | 30 | 74 | 0.3317 | 0.4925 | 0.4925 | 0.5587 | 0.22699999999999998 | win |
| earth_science | 1 | 31 | 83 | 0.1909 | 0.524 | 0.4935 | 0.4935 | 0.3026 | win |
| earth_science | 1 | 32 | 52 | 0.0 | 0.0 | 0.0948 | 0.1389 | 0.1389 | win |
| earth_science | 1 | 33 | 78 | 0.3109 | 0.9911 | 0.9888 | 0.9888 | 0.6779 | win |
| earth_science | 1 | 34 | 53 | 0.148 | 0.1815 | 0.1815 | 0.1815 | 0.0335 | win |
| earth_science | 1 | 35 | 70 | 0.5836 | 0.6267 | 0.6141 | 0.6141 | 0.03049999999999997 | win |
| earth_science | 1 | 36 | 34 | 0.1846 | 0.3869 | 0.3869 | 0.3066 | 0.122 | win |
| earth_science | 1 | 37 | 54 | 0.1396 | 0.3811 | 0.492 | 0.5068 | 0.3672 | win |
| earth_science | 1 | 38 | 15 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 39 | 75 | 0.9197 | 1.0 | 0.9197 | 0.9197 | 0.0 | tie |
| earth_science | 1 | 40 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 41 | 158 | 0.2044 | 0.3869 | 0.3869 | 0.3869 | 0.18250000000000002 | win |
| earth_science | 1 | 42 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 43 | 66 | 0.3066 | 1.0 | 1.0 | 1.0 | 0.6934 | win |
| earth_science | 1 | 44 | 65 | 0.0 | 0.1934 | 0.1934 | 0.1934 | 0.1934 | win |
| earth_science | 1 | 45 | 98 | 0.1909 | 0.3026 | 0.3026 | 0.3026 | 0.1117 | win |
| earth_science | 1 | 46 | 78 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| earth_science | 1 | 47 | 60 | 0.6754 | 0.9818 | 0.952 | 0.82 | 0.14459999999999995 | win |
| earth_science | 1 | 48 | 257 | 0.0 | 0.1846 | 0.403 | 0.4685 | 0.4685 | win |
| earth_science | 1 | 49 | 85 | 0.2891 | 0.6309 | 1.0 | 1.0 | 0.7109 | win |
| earth_science | 1 | 50 | 19 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 1 | 51 | 92 | 0.6934 | 0.6934 | 0.9197 | 0.9197 | 0.22629999999999995 | win |
| earth_science | 1 | 52 | 53 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 1 | 53 | 55 | 0.3066 | 0.6131 | 0.6131 | 0.6131 | 0.3065 | win |
| earth_science | 1 | 54 | 67 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 1 | 55 | 28 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 56 | 24 | 0.214 | 0.6277 | 0.7528 | 0.7528 | 0.5388000000000001 | win |
| earth_science | 1 | 57 | 66 | 0.3619 | 0.4773 | 0.4884 | 0.4773 | 0.1154 | win |
| earth_science | 1 | 58 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 59 | 63 | 0.6105 | 0.7921 | 0.7777 | 0.7777 | 0.1671999999999999 | win |
| earth_science | 1 | 60 | 17 | 0.0 | 0.3869 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 1 | 61 | 231 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 62 | 61 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 1 | 63 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 64 | 178 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 65 | 142 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 1 | 66 | 31 | 0.3869 | 1.0 | 1.0 | 1.0 | 0.6131 | win |
| earth_science | 1 | 67 | 66 | 0.1232 | 0.1301 | 0.0 | 0.1232 | 0.0 | tie |
| earth_science | 1 | 68 | 28 | 0.0 | 0.3903 | 0.3981 | 0.3843 | 0.3843 | win |
| earth_science | 1 | 69 | 74 | 0.0 | 0.2184 | 0.6131 | 0.6131 | 0.6131 | win |
| earth_science | 1 | 70 | 101 | 0.6068 | 0.573 | 0.5983 | 0.6218 | 0.015000000000000013 | win |
| earth_science | 1 | 71 | 112 | 0.7683 | 0.9818 | 1.0 | 1.0 | 0.23170000000000002 | win |
| earth_science | 1 | 72 | 36 | 0.8048 | 0.962 | 0.9829 | 1.0 | 0.19520000000000004 | win |
| earth_science | 1 | 73 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 74 | 72 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 1 | 75 | 80 | 0.8319 | 0.7877 | 0.9439 | 0.9439 | 0.11199999999999999 | win |
| earth_science | 1 | 76 | 122 | 0.2346 | 0.906 | 0.8855 | 0.7123 | 0.4777 | win |
| earth_science | 1 | 77 | 33 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 78 | 62 | 0.5667 | 0.3976 | 0.0 | 0.0 | -0.5667 | loss |
| earth_science | 1 | 79 | 201 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 80 | 27 | 0.4104 | 0.4935 | 0.4935 | 0.4935 | 0.08310000000000001 | win |
| earth_science | 1 | 81 | 127 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 1 | 82 | 65 | 0.8316 | 0.8175 | 0.8503 | 0.8772 | 0.045599999999999974 | win |
| earth_science | 1 | 83 | 64 | 0.34 | 0.9292 | 0.9292 | 0.9292 | 0.5892 | win |
| earth_science | 1 | 84 | 58 | 0.3333 | 0.0 | 0.3155 | 0.3155 | -0.017799999999999983 | loss |
| earth_science | 1 | 85 | 65 | 0.2749 | 0.2749 | 0.1184 | 0.1184 | -0.15649999999999997 | loss |
| earth_science | 1 | 86 | 51 | 0.0 | 0.3601 | 0.4852 | 0.5531 | 0.5531 | win |
| earth_science | 1 | 87 | 64 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 1 | 88 | 149 | 0.0 | 0.9829 | 0.9558 | 0.9059 | 0.9059 | win |
| earth_science | 1 | 89 | 270 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 90 | 35 | 0.6508 | 0.7654 | 0.7039 | 0.6364 | -0.01440000000000008 | loss |
| earth_science | 1 | 91 | 58 | 0.2346 | 0.6049 | 0.4693 | 0.4693 | 0.2347 | win |
| earth_science | 1 | 92 | 19 | 0.0 | 0.0795 | 0.0867 | 0.0 | 0.0 | tie |
| earth_science | 1 | 93 | 93 | 0.2837 | 0.5848 | 0.5726 | 0.5401 | 0.2564 | win |
| earth_science | 1 | 94 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 95 | 86 | 0.0 | 0.2692 | 0.3127 | 0.1391 | 0.1391 | win |
| earth_science | 1 | 96 | 57 | 0.0 | 0.7039 | 0.8194 | 0.8194 | 0.8194 | win |
| earth_science | 1 | 97 | 117 | 0.4693 | 0.6714 | 0.6508 | 0.4693 | 0.0 | tie |
| earth_science | 1 | 98 | 173 | 0.4966 | 0.9758 | 1.0 | 1.0 | 0.5034000000000001 | win |
| earth_science | 1 | 99 | 198 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 100 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 101 | 66 | 1.0 | 0.9197 | 0.6934 | 0.9197 | -0.08030000000000004 | loss |
| earth_science | 1 | 102 | 37 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 103 | 208 | 0.1772 | 0.1934 | 0.1934 | 0.1934 | 0.016199999999999992 | win |
| earth_science | 1 | 104 | 79 | 0.6509 | 0.6509 | 0.6509 | 0.6509 | 0.0 | tie |
| earth_science | 1 | 105 | 76 | 0.0 | 0.2346 | 0.4693 | 0.2961 | 0.2961 | win |
| earth_science | 1 | 106 | 38 | 0.3026 | 0.3026 | 0.3026 | 0.3026 | 0.0 | tie |
| earth_science | 1 | 107 | 84 | 0.4704 | 0.4522 | 0.1696 | 0.1696 | -0.30079999999999996 | loss |
| earth_science | 1 | 108 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 109 | 179 | 0.0 | 0.4809 | 0.5983 | 0.5834 | 0.5834 | win |
| earth_science | 1 | 110 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 1 | 111 | 89 | 0.1772 | 0.3869 | 0.6131 | 0.6131 | 0.43589999999999995 | win |
| earth_science | 1 | 112 | 43 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 1 | 113 | 50 | 0.0 | 0.2777 | 0.2727 | 0.3012 | 0.3012 | win |
| earth_science | 1 | 114 | 75 | 0.1681 | 0.3633 | 0.5414 | 0.5079 | 0.3398 | win |
| earth_science | 1 | 115 | 143 | 0.6121 | 0.6608 | 0.8304 | 0.8304 | 0.21830000000000005 | win |
| earth_science | 2 | 0 | 89 | 0.2372 | 0.8772 | 0.8772 | 0.8772 | 0.64 | win |
| earth_science | 2 | 1 | 67 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 2 | 2 | 46 | 0.0 | 0.6718 | 0.6788 | 0.692 | 0.692 | win |
| earth_science | 2 | 3 | 68 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 2 | 4 | 63 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| earth_science | 2 | 5 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 6 | 141 | 0.4982 | 0.4982 | 0.4982 | 0.4982 | 0.0 | tie |
| earth_science | 2 | 7 | 83 | 0.2184 | 0.8772 | 0.9197 | 0.9197 | 0.7012999999999999 | win |
| earth_science | 2 | 8 | 68 | 0.0 | 0.3333 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 2 | 9 | 120 | 0.3026 | 0.3476 | 0.3476 | 0.4989 | 0.19630000000000003 | win |
| earth_science | 2 | 10 | 40 | 0.0 | 0.2832 | 0.3469 | 0.3418 | 0.3418 | win |
| earth_science | 2 | 11 | 181 | 0.2463 | 0.2463 | 0.2463 | 0.2463 | 0.0 | tie |
| earth_science | 2 | 12 | 77 | 0.2249 | 0.3749 | 0.3749 | 0.3749 | 0.15000000000000002 | win |
| earth_science | 2 | 13 | 68 | 0.2201 | 0.359 | 0.3938 | 0.3715 | 0.1514 | win |
| earth_science | 2 | 14 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 15 | 56 | 0.5585 | 0.6367 | 0.6367 | 0.6367 | 0.07820000000000005 | win |
| earth_science | 2 | 16 | 106 | 0.0 | 0.6489 | 0.7936 | 0.782 | 0.782 | win |
| earth_science | 2 | 17 | 28 | 0.0 | 0.7936 | 0.8643 | 0.8512 | 0.8512 | win |
| earth_science | 2 | 18 | 111 | 0.559 | 0.8838 | 0.9178 | 0.962 | 0.4029999999999999 | win |
| earth_science | 2 | 19 | 64 | 0.6021 | 0.8551 | 0.8551 | 0.8551 | 0.253 | win |
| earth_science | 2 | 20 | 132 | 0.8268 | 0.5984 | 0.5934 | 0.577 | -0.24980000000000002 | loss |
| earth_science | 2 | 21 | 32 | 0.0 | 0.0875 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 22 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 23 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 24 | 80 | 0.2529 | 0.6414 | 0.7278 | 0.7278 | 0.4749 | win |
| earth_science | 2 | 25 | 30 | 0.1447 | 0.7885 | 0.7818 | 0.785 | 0.6403000000000001 | win |
| earth_science | 2 | 26 | 61 | 0.2048 | 0.4537 | 0.4537 | 0.4537 | 0.24889999999999998 | win |
| earth_science | 2 | 27 | 115 | 0.6579 | 0.7273 | 0.791 | 0.8007 | 0.14279999999999993 | win |
| earth_science | 2 | 28 | 93 | 0.0851 | 0.4548 | 0.338 | 0.3815 | 0.2964 | win |
| earth_science | 2 | 29 | 58 | 0.0 | 0.8007 | 0.8643 | 0.8643 | 0.8643 | win |
| earth_science | 2 | 30 | 74 | 0.3317 | 0.4124 | 0.4288 | 0.4925 | 0.1608 | win |
| earth_science | 2 | 31 | 83 | 0.1909 | 0.4539 | 0.4935 | 0.4935 | 0.3026 | win |
| earth_science | 2 | 32 | 52 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 33 | 78 | 0.3109 | 0.9911 | 0.9951 | 1.0 | 0.6891 | win |
| earth_science | 2 | 34 | 53 | 0.148 | 0.1564 | 0.1672 | 0.1672 | 0.019199999999999995 | win |
| earth_science | 2 | 35 | 70 | 0.5836 | 0.618 | 0.6621 | 0.6055 | 0.02190000000000003 | win |
| earth_science | 2 | 36 | 34 | 0.1846 | 0.3066 | 0.3066 | 0.3066 | 0.122 | win |
| earth_science | 2 | 37 | 54 | 0.1396 | 0.2122 | 0.359 | 0.359 | 0.21939999999999998 | win |
| earth_science | 2 | 38 | 15 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 39 | 75 | 0.9197 | 1.0 | 0.9197 | 0.9197 | 0.0 | tie |
| earth_science | 2 | 40 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 41 | 158 | 0.2044 | 0.3869 | 0.6131 | 0.3869 | 0.18250000000000002 | win |
| earth_science | 2 | 42 | 48 | 0.0 | 0.0 | 0.301 | 0.3155 | 0.3155 | win |
| earth_science | 2 | 43 | 66 | 0.3066 | 0.8772 | 1.0 | 1.0 | 0.6934 | win |
| earth_science | 2 | 44 | 65 | 0.0 | 0.1934 | 0.1934 | 0.1934 | 0.1934 | win |
| earth_science | 2 | 45 | 98 | 0.1909 | 0.3026 | 0.3026 | 0.3026 | 0.1117 | win |
| earth_science | 2 | 46 | 78 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| earth_science | 2 | 47 | 60 | 0.6754 | 0.7608 | 0.8052 | 0.7756 | 0.10019999999999996 | win |
| earth_science | 2 | 48 | 257 | 0.0 | 0.1846 | 0.4228 | 0.6934 | 0.6934 | win |
| earth_science | 2 | 49 | 85 | 0.2891 | 1.0 | 1.0 | 1.0 | 0.7109 | win |
| earth_science | 2 | 50 | 19 | 0.4307 | 1.0 | 1.0 | 1.0 | 0.5692999999999999 | win |
| earth_science | 2 | 51 | 92 | 0.6934 | 0.9197 | 0.9197 | 0.9197 | 0.22629999999999995 | win |
| earth_science | 2 | 52 | 53 | 0.0 | 0.4307 | 1.0 | 0.6309 | 0.6309 | win |
| earth_science | 2 | 53 | 55 | 0.3066 | 0.6131 | 0.6131 | 0.6131 | 0.3065 | win |
| earth_science | 2 | 54 | 67 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 2 | 55 | 28 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 56 | 24 | 0.214 | 0.7569 | 0.7569 | 0.7528 | 0.5388000000000001 | win |
| earth_science | 2 | 57 | 66 | 0.3619 | 0.452 | 0.3664 | 0.4884 | 0.1265 | win |
| earth_science | 2 | 58 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 59 | 63 | 0.6105 | 0.767 | 0.8194 | 0.8194 | 0.20889999999999997 | win |
| earth_science | 2 | 60 | 17 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 2 | 61 | 231 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 62 | 61 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| earth_science | 2 | 63 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 64 | 178 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 65 | 142 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 2 | 66 | 31 | 0.3869 | 1.0 | 1.0 | 1.0 | 0.6131 | win |
| earth_science | 2 | 67 | 66 | 0.1232 | 0.2913 | 0.151 | 0.1301 | 0.0068999999999999895 | win |
| earth_science | 2 | 68 | 28 | 0.0 | 0.4216 | 0.4138 | 0.4034 | 0.4034 | win |
| earth_science | 2 | 69 | 74 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| earth_science | 2 | 70 | 101 | 0.6068 | 0.6296 | 0.573 | 0.6164 | 0.009599999999999942 | win |
| earth_science | 2 | 71 | 112 | 0.7683 | 1.0 | 1.0 | 1.0 | 0.23170000000000002 | win |
| earth_science | 2 | 72 | 36 | 0.8048 | 1.0 | 1.0 | 1.0 | 0.19520000000000004 | win |
| earth_science | 2 | 73 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 74 | 72 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 2 | 75 | 80 | 0.8319 | 0.928 | 0.9494 | 0.9268 | 0.09489999999999998 | win |
| earth_science | 2 | 76 | 122 | 0.2346 | 1.0 | 0.6979 | 0.6979 | 0.46329999999999993 | win |
| earth_science | 2 | 77 | 33 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 78 | 62 | 0.5667 | 0.3425 | 0.0867 | 0.0 | -0.5667 | loss |
| earth_science | 2 | 79 | 201 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 80 | 27 | 0.4104 | 0.4935 | 0.4935 | 0.4935 | 0.08310000000000001 | win |
| earth_science | 2 | 81 | 127 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 2 | 82 | 65 | 0.8316 | 0.8316 | 1.0 | 1.0 | 0.1684 | win |
| earth_science | 2 | 83 | 64 | 0.34 | 0.9292 | 0.9292 | 0.9292 | 0.5892 | win |
| earth_science | 2 | 84 | 58 | 0.3333 | 0.3155 | 0.301 | 0.3155 | -0.017799999999999983 | loss |
| earth_science | 2 | 85 | 65 | 0.2749 | 0.2749 | 0.2749 | 0.1374 | -0.13749999999999998 | loss |
| earth_science | 2 | 86 | 51 | 0.0 | 0.312 | 0.4462 | 0.4522 | 0.4522 | win |
| earth_science | 2 | 87 | 64 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| earth_science | 2 | 88 | 149 | 0.0 | 0.9109 | 0.9558 | 0.9558 | 0.9558 | win |
| earth_science | 2 | 89 | 270 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 90 | 35 | 0.6508 | 0.6508 | 0.6257 | 0.6173 | -0.033500000000000085 | loss |
| earth_science | 2 | 91 | 58 | 0.2346 | 0.4693 | 0.4693 | 0.4693 | 0.2347 | win |
| earth_science | 2 | 92 | 19 | 0.0 | 0.0916 | 0.1063 | 0.1063 | 0.1063 | win |
| earth_science | 2 | 93 | 93 | 0.2837 | 0.6448 | 0.5833 | 0.6039 | 0.3202 | win |
| earth_science | 2 | 94 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 95 | 86 | 0.0 | 0.3904 | 0.1301 | 0.151 | 0.151 | win |
| earth_science | 2 | 96 | 57 | 0.0 | 0.8603 | 0.852 | 0.8603 | 0.8603 | win |
| earth_science | 2 | 97 | 117 | 0.4693 | 0.7654 | 0.7654 | 0.7654 | 0.2961 | win |
| earth_science | 2 | 98 | 173 | 0.4966 | 0.9896 | 0.9896 | 0.9818 | 0.4852 | win |
| earth_science | 2 | 99 | 198 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 100 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 101 | 66 | 1.0 | 0.9197 | 0.6934 | 0.9197 | -0.08030000000000004 | loss |
| earth_science | 2 | 102 | 37 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 103 | 208 | 0.1772 | 0.2184 | 0.2184 | 0.2641 | 0.0869 | win |
| earth_science | 2 | 104 | 79 | 0.6509 | 0.6509 | 0.6509 | 0.6241 | -0.026800000000000046 | loss |
| earth_science | 2 | 105 | 76 | 0.0 | 0.2346 | 0.2346 | 0.2346 | 0.2346 | win |
| earth_science | 2 | 106 | 38 | 0.3026 | 0.3026 | 0.3026 | 0.3026 | 0.0 | tie |
| earth_science | 2 | 107 | 84 | 0.4704 | 0.5684 | 0.3452 | 0.3452 | -0.12519999999999998 | loss |
| earth_science | 2 | 108 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 109 | 179 | 0.0 | 0.4369 | 0.4582 | 0.6218 | 0.6218 | win |
| earth_science | 2 | 110 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| earth_science | 2 | 111 | 89 | 0.1772 | 0.6131 | 0.6131 | 0.6131 | 0.43589999999999995 | win |
| earth_science | 2 | 112 | 43 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| earth_science | 2 | 113 | 50 | 0.0 | 0.2298 | 0.2844 | 0.4422 | 0.4422 | win |
| earth_science | 2 | 114 | 75 | 0.1681 | 0.3904 | 0.3904 | 0.3904 | 0.22230000000000003 | win |
| earth_science | 2 | 115 | 143 | 0.6121 | 0.8304 | 0.8539 | 0.8304 | 0.21830000000000005 | win |
| economics | 0 | 0 | 153 | 0.0 | 0.3869 | 0.4221 | 0.5248 | 0.5248 | win |
| economics | 0 | 1 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 2 | 84 | 0.1815 | 0.1815 | 0.8072 | 0.7921 | 0.6106 | win |
| economics | 0 | 3 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 4 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 5 | 195 | 0.0 | 0.142 | 0.4937 | 0.4729 | 0.4729 | win |
| economics | 0 | 6 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 7 | 111 | 0.1934 | 0.1846 | 0.0 | 0.0 | -0.1934 | loss |
| economics | 0 | 8 | 113 | 0.2961 | 0.0 | 0.0 | 0.0 | -0.2961 | loss |
| economics | 0 | 9 | 73 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 10 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 11 | 185 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 12 | 51 | 0.0 | 0.3869 | 0.3869 | 0.3869 | 0.3869 | win |
| economics | 0 | 13 | 115 | 0.4326 | 0.9852 | 1.0 | 1.0 | 0.5674 | win |
| economics | 0 | 14 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 15 | 99 | 0.0 | 0.3155 | 0.3155 | 0.4307 | 0.4307 | win |
| economics | 0 | 16 | 368 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 17 | 151 | 0.1389 | 0.2182 | 0.1799 | 0.2436 | 0.10470000000000002 | win |
| economics | 0 | 18 | 104 | 1.0 | 0.6309 | 1.0 | 0.6309 | -0.3691 | loss |
| economics | 0 | 19 | 75 | 0.0911 | 0.4725 | 0.5842 | 0.5842 | 0.49310000000000004 | win |
| economics | 0 | 20 | 62 | 0.0827 | 0.0916 | 0.0916 | 0.0827 | 0.0 | tie |
| economics | 0 | 21 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 22 | 129 | 0.2184 | 0.2044 | 0.2372 | 0.5714 | 0.353 | win |
| economics | 0 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 24 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 25 | 137 | 0.8166 | 0.3341 | 0.3341 | 0.3273 | -0.4893 | loss |
| economics | 0 | 26 | 124 | 0.8358 | 0.9337 | 0.858 | 0.7818 | -0.05399999999999994 | loss |
| economics | 0 | 27 | 75 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 0 | 28 | 328 | 0.5424 | 0.6489 | 0.6489 | 0.6489 | 0.10650000000000004 | win |
| economics | 0 | 29 | 186 | 0.1672 | 0.1815 | 0.1815 | 0.2021 | 0.034900000000000014 | win |
| economics | 0 | 30 | 337 | 0.1331 | 0.2115 | 0.2305 | 0.2934 | 0.1603 | win |
| economics | 0 | 31 | 217 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 32 | 145 | 0.0948 | 0.1389 | 0.1389 | 0.1389 | 0.0441 | win |
| economics | 0 | 33 | 54 | 1.0 | 1.0 | 1.0 | 0.6309 | -0.3691 | loss |
| economics | 0 | 34 | 44 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 35 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 36 | 123 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| economics | 0 | 37 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 38 | 133 | 0.0 | 0.8319 | 0.8319 | 0.8319 | 0.8319 | win |
| economics | 0 | 39 | 136 | 0.1009 | 0.1989 | 0.0 | 0.0 | -0.1009 | loss |
| economics | 0 | 40 | 181 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 41 | 64 | 0.0827 | 0.0 | 0.0 | 0.0 | -0.0827 | loss |
| economics | 0 | 42 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 43 | 80 | 0.0 | 0.0 | 0.3155 | 0.3333 | 0.3333 | win |
| economics | 0 | 44 | 136 | 0.0 | 0.3933 | 0.4221 | 0.5101 | 0.5101 | win |
| economics | 0 | 45 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 46 | 69 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| economics | 0 | 47 | 113 | 0.0948 | 0.2248 | 0.142 | 0.1396 | 0.044800000000000006 | win |
| economics | 0 | 48 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 49 | 84 | 0.6173 | 0.9364 | 0.9306 | 0.9306 | 0.3133 | win |
| economics | 0 | 50 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 51 | 79 | 0.1846 | 0.6131 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 0 | 52 | 87 | 0.3854 | 0.5364 | 0.5364 | 0.5029 | 0.1175 | win |
| economics | 0 | 53 | 151 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 54 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 55 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 56 | 114 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 0 | 57 | 179 | 0.1357 | 0.4693 | 0.4693 | 0.4693 | 0.3336 | win |
| economics | 0 | 58 | 87 | 0.0 | 0.0 | 0.3155 | 0.301 | 0.301 | win |
| economics | 0 | 59 | 80 | 0.0 | 0.6309 | 1.0 | 1.0 | 1.0 | win |
| economics | 0 | 60 | 118 | 0.1175 | 0.1391 | 0.1391 | 0.1301 | 0.0126 | win |
| economics | 0 | 61 | 80 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 62 | 94 | 0.2641 | 0.6131 | 0.6131 | 0.6131 | 0.349 | win |
| economics | 0 | 63 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 64 | 149 | 0.0 | 0.0 | 0.2372 | 0.1846 | 0.1846 | win |
| economics | 0 | 65 | 346 | 0.0 | 0.2711 | 0.4925 | 0.4666 | 0.4666 | win |
| economics | 0 | 66 | 112 | 0.2641 | 1.0 | 1.0 | 1.0 | 0.7359 | win |
| economics | 0 | 67 | 267 | 0.301 | 0.0 | 0.0 | 0.0 | -0.301 | loss |
| economics | 0 | 68 | 150 | 0.0 | 0.3616 | 0.1734 | 0.1374 | 0.1374 | win |
| economics | 0 | 69 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 70 | 249 | 0.6934 | 0.6934 | 0.6934 | 0.6934 | 0.0 | tie |
| economics | 0 | 71 | 124 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 72 | 100 | 0.0 | 0.4307 | 0.6309 | 0.5 | 0.5 | win |
| economics | 0 | 73 | 115 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 74 | 71 | 0.1021 | 0.1461 | 0.214 | 0.1696 | 0.0675 | win |
| economics | 0 | 75 | 211 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 76 | 325 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 77 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 78 | 40 | 0.1846 | 0.6131 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 0 | 79 | 155 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 0 | 80 | 334 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 81 | 54 | 0.0 | 0.3562 | 0.3155 | 0.4307 | 0.4307 | win |
| economics | 0 | 82 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 83 | 266 | 0.4577 | 0.702 | 0.7859 | 0.782 | 0.32430000000000003 | win |
| economics | 0 | 84 | 102 | 0.0 | 0.0694 | 0.2844 | 0.2141 | 0.2141 | win |
| economics | 0 | 85 | 101 | 1.0 | 1.0 | 0.6309 | 0.6309 | -0.3691 | loss |
| economics | 0 | 86 | 77 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 87 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 88 | 44 | 0.0 | 0.5 | 0.6309 | 0.5 | 0.5 | win |
| economics | 0 | 89 | 52 | 0.301 | 0.3562 | 0.3869 | 0.4307 | 0.12970000000000004 | win |
| economics | 0 | 90 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 91 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 92 | 126 | 1.0 | 0.9266 | 0.9306 | 0.9337 | -0.06630000000000003 | loss |
| economics | 0 | 93 | 90 | 0.2641 | 0.6053 | 0.6241 | 0.6241 | 0.36 | win |
| economics | 0 | 94 | 47 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 95 | 46 | 0.6309 | 0.5 | 0.5 | 0.5 | -0.13090000000000002 | loss |
| economics | 0 | 96 | 72 | 0.0663 | 0.2985 | 0.3149 | 0.2985 | 0.2322 | win |
| economics | 0 | 97 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 98 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 99 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 100 | 91 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 101 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 0 | 102 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 0 | 153 | 0.0 | 0.5199 | 0.697 | 0.7393 | 0.7393 | win |
| economics | 1 | 1 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 2 | 84 | 0.1815 | 0.4317 | 0.2961 | 0.6257 | 0.44420000000000004 | win |
| economics | 1 | 3 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 4 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 5 | 195 | 0.0 | 0.2048 | 0.3024 | 0.4035 | 0.4035 | win |
| economics | 1 | 6 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 7 | 111 | 0.1934 | 0.0 | 0.0 | 0.0 | -0.1934 | loss |
| economics | 1 | 8 | 113 | 0.2961 | 0.0 | 0.0 | 0.0 | -0.2961 | loss |
| economics | 1 | 9 | 73 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 10 | 170 | 0.0 | 0.1783 | 0.1807 | 0.1846 | 0.1846 | win |
| economics | 1 | 11 | 185 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 12 | 51 | 0.0 | 0.4307 | 0.4307 | 0.4307 | 0.4307 | win |
| economics | 1 | 13 | 115 | 0.4326 | 0.8359 | 1.0 | 1.0 | 0.5674 | win |
| economics | 1 | 14 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 15 | 99 | 0.0 | 0.4307 | 0.4307 | 0.3869 | 0.3869 | win |
| economics | 1 | 16 | 368 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 17 | 151 | 0.1389 | 0.1488 | 0.1584 | 0.1584 | 0.019500000000000017 | win |
| economics | 1 | 18 | 104 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 19 | 75 | 0.0911 | 0.2125 | 0.3894 | 0.3771 | 0.286 | win |
| economics | 1 | 20 | 62 | 0.0827 | 0.1622 | 0.1622 | 0.1622 | 0.07950000000000002 | win |
| economics | 1 | 21 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 22 | 129 | 0.2184 | 0.3869 | 0.5714 | 0.3066 | 0.08819999999999997 | win |
| economics | 1 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 24 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 25 | 137 | 0.8166 | 0.2999 | 0.312 | 0.3437 | -0.4729 | loss |
| economics | 1 | 26 | 124 | 0.8358 | 0.858 | 0.9216 | 0.839 | 0.0031999999999999806 | win |
| economics | 1 | 27 | 75 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 28 | 328 | 0.5424 | 0.6137 | 0.6372 | 0.6489 | 0.10650000000000004 | win |
| economics | 1 | 29 | 186 | 0.1672 | 0.1672 | 0.1672 | 0.1815 | 0.014300000000000007 | win |
| economics | 1 | 30 | 337 | 0.1331 | 0.3933 | 0.3273 | 0.3273 | 0.19419999999999998 | win |
| economics | 1 | 31 | 217 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 32 | 145 | 0.0948 | 0.2201 | 0.1389 | 0.1389 | 0.0441 | win |
| economics | 1 | 33 | 54 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 34 | 44 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 35 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 36 | 123 | 0.0 | 0.6309 | 1.0 | 1.0 | 1.0 | win |
| economics | 1 | 37 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 38 | 133 | 0.0 | 0.8319 | 0.8319 | 0.8319 | 0.8319 | win |
| economics | 1 | 39 | 136 | 0.1009 | 0.0911 | 0.0 | 0.0 | -0.1009 | loss |
| economics | 1 | 40 | 181 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 41 | 64 | 0.0827 | 0.0 | 0.0 | 0.0 | -0.0827 | loss |
| economics | 1 | 42 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 43 | 80 | 0.0 | 0.0 | 0.0 | 0.3155 | 0.3155 | win |
| economics | 1 | 44 | 136 | 0.0 | 0.5384 | 0.5321 | 0.6122 | 0.6122 | win |
| economics | 1 | 45 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 46 | 69 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| economics | 1 | 47 | 113 | 0.0948 | 0.3032 | 0.3005 | 0.4296 | 0.3348 | win |
| economics | 1 | 48 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 49 | 84 | 0.6173 | 0.8701 | 0.9337 | 0.9364 | 0.31910000000000005 | win |
| economics | 1 | 50 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 51 | 79 | 0.1846 | 0.6131 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 1 | 52 | 87 | 0.3854 | 0.3072 | 0.3638 | 0.2463 | -0.13910000000000003 | loss |
| economics | 1 | 53 | 151 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 54 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 55 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 56 | 114 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 57 | 179 | 0.1357 | 0.2961 | 0.2961 | 0.4693 | 0.3336 | win |
| economics | 1 | 58 | 87 | 0.0 | 0.0 | 0.2891 | 0.2891 | 0.2891 | win |
| economics | 1 | 59 | 80 | 0.0 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | win |
| economics | 1 | 60 | 118 | 0.1175 | 0.1232 | 0.1175 | 0.1391 | 0.021600000000000008 | win |
| economics | 1 | 61 | 80 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 62 | 94 | 0.2641 | 0.6131 | 0.6131 | 0.6131 | 0.349 | win |
| economics | 1 | 63 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 64 | 149 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 65 | 346 | 0.0 | 0.3635 | 0.5591 | 0.5767 | 0.5767 | win |
| economics | 1 | 66 | 112 | 0.2641 | 0.8503 | 1.0 | 1.0 | 0.7359 | win |
| economics | 1 | 67 | 267 | 0.301 | 0.0 | 0.0 | 0.0 | -0.301 | loss |
| economics | 1 | 68 | 150 | 0.0 | 0.1734 | 0.2749 | 0.2749 | 0.2749 | win |
| economics | 1 | 69 | 98 | 0.0 | 0.3333 | 0.3869 | 0.6309 | 0.6309 | win |
| economics | 1 | 70 | 249 | 0.6934 | 0.6934 | 0.6934 | 0.6509 | -0.04249999999999998 | loss |
| economics | 1 | 71 | 124 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 72 | 100 | 0.0 | 0.5 | 0.5 | 0.5 | 0.5 | win |
| economics | 1 | 73 | 115 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 74 | 71 | 0.1021 | 0.1696 | 0.1696 | 0.1312 | 0.029100000000000015 | win |
| economics | 1 | 75 | 211 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 76 | 325 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 77 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 78 | 40 | 0.1846 | 0.3869 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 1 | 79 | 155 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 80 | 334 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 81 | 54 | 0.0 | 0.0 | 0.3869 | 0.3869 | 0.3869 | win |
| economics | 1 | 82 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 83 | 266 | 0.4577 | 0.7058 | 0.7152 | 0.7846 | 0.32689999999999997 | win |
| economics | 1 | 84 | 102 | 0.0 | 0.2521 | 0.0734 | 0.0694 | 0.0694 | win |
| economics | 1 | 85 | 101 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 1 | 86 | 77 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 87 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 88 | 44 | 0.0 | 0.5 | 0.5 | 0.5 | 0.5 | win |
| economics | 1 | 89 | 52 | 0.301 | 1.0 | 0.5 | 0.3869 | 0.08590000000000003 | win |
| economics | 1 | 90 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 91 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 92 | 126 | 1.0 | 0.9306 | 0.9266 | 0.9364 | -0.06359999999999999 | loss |
| economics | 1 | 93 | 90 | 0.2641 | 0.6241 | 0.5438 | 0.5438 | 0.27969999999999995 | win |
| economics | 1 | 94 | 47 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 95 | 46 | 0.6309 | 0.4307 | 0.5 | 0.5 | -0.13090000000000002 | loss |
| economics | 1 | 96 | 72 | 0.0663 | 0.2935 | 0.2985 | 0.2201 | 0.1538 | win |
| economics | 1 | 97 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 98 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 99 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 100 | 91 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 101 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 1 | 102 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 0 | 153 | 0.0 | 0.5248 | 0.5111 | 0.5681 | 0.5681 | win |
| economics | 2 | 1 | 87 | 0.0 | 0.0 | 0.0 | 0.1078 | 0.1078 | win |
| economics | 2 | 2 | 84 | 0.1815 | 0.4367 | 0.6338 | 0.672 | 0.49050000000000005 | win |
| economics | 2 | 3 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 4 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 5 | 195 | 0.0 | 0.1389 | 0.4226 | 0.4888 | 0.4888 | win |
| economics | 2 | 6 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 7 | 111 | 0.1934 | 0.2641 | 0.2184 | 0.1772 | -0.016199999999999992 | loss |
| economics | 2 | 8 | 113 | 0.2961 | 0.148 | 0.0 | 0.0 | -0.2961 | loss |
| economics | 2 | 9 | 73 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 10 | 170 | 0.0 | 0.0795 | 0.0795 | 0.0916 | 0.0916 | win |
| economics | 2 | 11 | 185 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 12 | 51 | 0.0 | 0.3869 | 0.4307 | 0.4307 | 0.4307 | win |
| economics | 2 | 13 | 115 | 0.4326 | 0.912 | 0.9963 | 1.0 | 0.5674 | win |
| economics | 2 | 14 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 15 | 99 | 0.0 | 0.6309 | 0.4307 | 0.4307 | 0.4307 | win |
| economics | 2 | 16 | 368 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 17 | 151 | 0.1389 | 0.2941 | 0.2248 | 0.1546 | 0.015699999999999992 | win |
| economics | 2 | 18 | 104 | 1.0 | 0.5 | 0.6309 | 0.6309 | -0.3691 | loss |
| economics | 2 | 19 | 75 | 0.0911 | 0.3379 | 0.4089 | 0.4158 | 0.3247 | win |
| economics | 2 | 20 | 62 | 0.0827 | 0.0827 | 0.0827 | 0.1662 | 0.08349999999999999 | win |
| economics | 2 | 21 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 22 | 129 | 0.2184 | 0.2372 | 0.5714 | 0.3869 | 0.1685 | win |
| economics | 2 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 24 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 25 | 137 | 0.8166 | 0.4131 | 0.3783 | 0.4073 | -0.4093 | loss |
| economics | 2 | 26 | 124 | 0.8358 | 0.7538 | 0.7386 | 0.7538 | -0.08199999999999996 | loss |
| economics | 2 | 27 | 75 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 2 | 28 | 328 | 0.5424 | 0.6372 | 0.6489 | 0.6489 | 0.10650000000000004 | win |
| economics | 2 | 29 | 186 | 0.1672 | 0.1815 | 0.2346 | 0.2346 | 0.06740000000000002 | win |
| economics | 2 | 30 | 337 | 0.1331 | 0.0851 | 0.1737 | 0.2122 | 0.0791 | win |
| economics | 2 | 31 | 217 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 32 | 145 | 0.0948 | 0.1389 | 0.1389 | 0.1389 | 0.0441 | win |
| economics | 2 | 33 | 54 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 2 | 34 | 44 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 35 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 36 | 123 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| economics | 2 | 37 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 38 | 133 | 0.0 | 0.9709 | 0.9709 | 0.9709 | 0.9709 | win |
| economics | 2 | 39 | 136 | 0.1009 | 0.0 | 0.0 | 0.0 | -0.1009 | loss |
| economics | 2 | 40 | 181 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 41 | 64 | 0.0827 | 0.0 | 0.0 | 0.0 | -0.0827 | loss |
| economics | 2 | 42 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 43 | 80 | 0.0 | 0.0 | 0.0 | 0.2891 | 0.2891 | win |
| economics | 2 | 44 | 136 | 0.0 | 0.233 | 0.5104 | 0.5907 | 0.5907 | win |
| economics | 2 | 45 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 46 | 69 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| economics | 2 | 47 | 113 | 0.0948 | 0.4139 | 0.5709 | 0.7065 | 0.6117 | win |
| economics | 2 | 48 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 49 | 84 | 0.6173 | 1.0 | 1.0 | 1.0 | 0.38270000000000004 | win |
| economics | 2 | 50 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 51 | 79 | 0.1846 | 0.3869 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 2 | 52 | 87 | 0.3854 | 0.5155 | 0.3764 | 0.3695 | -0.015900000000000025 | loss |
| economics | 2 | 53 | 151 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 54 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 55 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 56 | 114 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 2 | 57 | 179 | 0.1357 | 0.2961 | 0.2961 | 0.4693 | 0.3336 | win |
| economics | 2 | 58 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 59 | 80 | 0.0 | 1.0 | 1.0 | 0.6309 | 0.6309 | win |
| economics | 2 | 60 | 118 | 0.1175 | 0.0 | 0.0 | 0.0 | -0.1175 | loss |
| economics | 2 | 61 | 80 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 62 | 94 | 0.2641 | 0.6131 | 0.6131 | 0.6131 | 0.349 | win |
| economics | 2 | 63 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 64 | 149 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 65 | 346 | 0.0 | 0.7124 | 0.7163 | 0.7163 | 0.7163 | win |
| economics | 2 | 66 | 112 | 0.2641 | 1.0 | 1.0 | 1.0 | 0.7359 | win |
| economics | 2 | 67 | 267 | 0.301 | 0.0 | 0.0 | 0.0 | -0.301 | loss |
| economics | 2 | 68 | 150 | 0.0 | 0.0795 | 0.0916 | 0.1734 | 0.1734 | win |
| economics | 2 | 69 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 70 | 249 | 0.6934 | 0.6509 | 0.6934 | 0.9197 | 0.22629999999999995 | win |
| economics | 2 | 71 | 124 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 72 | 100 | 0.0 | 0.4307 | 0.4307 | 0.5 | 0.5 | win |
| economics | 2 | 73 | 115 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 74 | 71 | 0.1021 | 0.1461 | 0.1208 | 0.1131 | 0.01100000000000001 | win |
| economics | 2 | 75 | 211 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 76 | 325 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 77 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 78 | 40 | 0.1846 | 0.3066 | 0.6131 | 0.6131 | 0.4285 | win |
| economics | 2 | 79 | 155 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 2 | 80 | 334 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 81 | 54 | 0.0 | 0.3562 | 0.3155 | 0.301 | 0.301 | win |
| economics | 2 | 82 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 83 | 266 | 0.4577 | 0.7631 | 0.791 | 0.7936 | 0.3359 | win |
| economics | 2 | 84 | 102 | 0.0 | 0.137 | 0.1993 | 0.2154 | 0.2154 | win |
| economics | 2 | 85 | 101 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| economics | 2 | 86 | 77 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 87 | 30 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 88 | 44 | 0.0 | 0.5 | 0.6309 | 0.6309 | 0.6309 | win |
| economics | 2 | 89 | 52 | 0.301 | 0.0 | 0.4307 | 0.4307 | 0.12970000000000004 | win |
| economics | 2 | 90 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 91 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 92 | 126 | 1.0 | 0.858 | 0.863 | 0.8604 | -0.13959999999999995 | loss |
| economics | 2 | 93 | 90 | 0.2641 | 0.6241 | 0.6241 | 0.8175 | 0.5534 | win |
| economics | 2 | 94 | 47 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 95 | 46 | 0.6309 | 0.3869 | 0.5 | 0.5 | -0.13090000000000002 | loss |
| economics | 2 | 96 | 72 | 0.0663 | 0.2201 | 0.2201 | 0.2201 | 0.1538 | win |
| economics | 2 | 97 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 98 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 99 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 100 | 91 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 101 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| economics | 2 | 102 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 0 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 1 | 42 | 0.4986 | 0.858 | 0.7968 | 0.6489 | 0.15030000000000004 | win |
| psychology | 0 | 2 | 187 | 0.0 | 0.3869 | 0.3333 | 0.3333 | 0.3333 | win |
| psychology | 0 | 3 | 88 | 0.0 | 0.403 | 0.5013 | 0.5438 | 0.5438 | win |
| psychology | 0 | 4 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 5 | 340 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 6 | 134 | 0.1952 | 0.1952 | 0.1952 | 0.1952 | 0.0 | tie |
| psychology | 0 | 7 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 8 | 115 | 0.0 | 0.0 | 0.3155 | 0.5 | 0.5 | win |
| psychology | 0 | 9 | 78 | 0.188 | 0.7277 | 0.7323 | 0.6479 | 0.45990000000000003 | win |
| psychology | 0 | 10 | 86 | 0.0 | 0.1672 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 11 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 12 | 52 | 0.0 | 0.6309 | 1.0 | 1.0 | 1.0 | win |
| psychology | 0 | 13 | 43 | 0.2051 | 0.1799 | 0.1732 | 0.1635 | -0.0416 | loss |
| psychology | 0 | 14 | 89 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 15 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 16 | 64 | 0.0 | 0.5013 | 0.4685 | 0.4685 | 0.4685 | win |
| psychology | 0 | 17 | 113 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 18 | 40 | 0.1303 | 0.8535 | 0.8535 | 0.8325 | 0.7022 | win |
| psychology | 0 | 19 | 53 | 0.9829 | 0.9709 | 0.9709 | 0.9558 | -0.027100000000000013 | loss |
| psychology | 0 | 20 | 176 | 0.0 | 0.1772 | 0.3066 | 0.2641 | 0.2641 | win |
| psychology | 0 | 21 | 321 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 22 | 257 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 24 | 106 | 0.0 | 0.5 | 0.4307 | 0.4307 | 0.4307 | win |
| psychology | 0 | 25 | 82 | 0.2641 | 0.3869 | 0.6131 | 0.6131 | 0.349 | win |
| psychology | 0 | 26 | 138 | 0.0 | 0.3333 | 0.6309 | 0.5 | 0.5 | win |
| psychology | 0 | 27 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 28 | 289 | 0.0 | 0.0 | 0.0 | 0.1413 | 0.1413 | win |
| psychology | 0 | 29 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 30 | 81 | 0.9177 | 1.0 | 1.0 | 0.9829 | 0.06520000000000004 | win |
| psychology | 0 | 31 | 171 | 0.2346 | 0.906 | 0.7328 | 0.7328 | 0.4982 | win |
| psychology | 0 | 32 | 146 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 33 | 132 | 0.0 | 0.3869 | 1.0 | 1.0 | 1.0 | win |
| psychology | 0 | 34 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 35 | 186 | 0.2489 | 0.9266 | 0.9306 | 0.9306 | 0.6817 | win |
| psychology | 0 | 36 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 37 | 148 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 38 | 73 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 0 | 39 | 32 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 40 | 45 | 0.0 | 0.3869 | 0.6131 | 0.6131 | 0.6131 | win |
| psychology | 0 | 41 | 32 | 0.1357 | 0.1815 | 0.1815 | 0.2021 | 0.06640000000000001 | win |
| psychology | 0 | 42 | 137 | 0.3149 | 0.7026 | 0.5631 | 0.5631 | 0.24820000000000003 | win |
| psychology | 0 | 43 | 109 | 0.0 | 0.3066 | 0.3869 | 0.3869 | 0.3869 | win |
| psychology | 0 | 44 | 215 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 45 | 64 | 0.0 | 0.1772 | 0.1934 | 0.1934 | 0.1934 | win |
| psychology | 0 | 46 | 77 | 0.0694 | 0.2201 | 0.2201 | 0.2201 | 0.1507 | win |
| psychology | 0 | 47 | 86 | 0.0 | 0.8512 | 0.9337 | 0.8701 | 0.8701 | win |
| psychology | 0 | 48 | 29 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 0 | 49 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 50 | 198 | 0.0 | 0.0 | 0.0636 | 0.0663 | 0.0663 | win |
| psychology | 0 | 51 | 44 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 0 | 52 | 152 | 0.0 | 0.0 | 0.4307 | 1.0 | 1.0 | win |
| psychology | 0 | 53 | 86 | 0.0 | 0.3333 | 0.5 | 0.6309 | 0.6309 | win |
| psychology | 0 | 54 | 179 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 55 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 56 | 187 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 57 | 74 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| psychology | 0 | 58 | 137 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 59 | 162 | 0.7668 | 0.8665 | 0.8665 | 0.9447 | 0.17789999999999995 | win |
| psychology | 0 | 60 | 126 | 0.0 | 0.3854 | 0.4144 | 0.4144 | 0.4144 | win |
| psychology | 0 | 61 | 96 | 0.8772 | 0.8772 | 0.9197 | 0.9197 | 0.04249999999999998 | win |
| psychology | 0 | 62 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 63 | 100 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 64 | 46 | 0.0 | 0.301 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 65 | 73 | 0.0 | 0.0 | 0.0 | 0.1131 | 0.1131 | win |
| psychology | 0 | 66 | 143 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 0 | 67 | 90 | 0.1772 | 0.4911 | 0.5803 | 0.6053 | 0.4280999999999999 | win |
| psychology | 0 | 68 | 43 | 0.3333 | 0.6309 | 0.6309 | 0.5 | 0.16670000000000001 | win |
| psychology | 0 | 69 | 36 | 1.0 | 1.0 | 0.5 | 0.6309 | -0.3691 | loss |
| psychology | 0 | 70 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 71 | 191 | 0.0851 | 0.1799 | 0.2547 | 0.2835 | 0.19839999999999997 | win |
| psychology | 0 | 72 | 139 | 0.4252 | 0.7152 | 0.7184 | 0.7184 | 0.2932 | win |
| psychology | 0 | 73 | 181 | 0.0 | 0.301 | 0.4307 | 0.4307 | 0.4307 | win |
| psychology | 0 | 74 | 31 | 0.1672 | 0.148 | 0.0 | 0.0 | -0.1672 | loss |
| psychology | 0 | 75 | 121 | 0.0 | 0.0 | 0.3155 | 0.3155 | 0.3155 | win |
| psychology | 0 | 76 | 117 | 0.0 | 0.1635 | 0.1635 | 0.1732 | 0.1732 | win |
| psychology | 0 | 77 | 69 | 0.0 | 0.0 | 0.6309 | 0.6309 | 0.6309 | win |
| psychology | 0 | 78 | 162 | 0.0 | 0.0 | 0.0 | 0.1846 | 0.1846 | win |
| psychology | 0 | 79 | 135 | 0.0 | 0.5 | 0.5 | 0.6309 | 0.6309 | win |
| psychology | 0 | 80 | 160 | 0.0 | 0.5 | 0.3333 | 0.0 | 0.0 | tie |
| psychology | 0 | 81 | 61 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 0 | 82 | 63 | 0.0 | 0.3911 | 0.4776 | 0.4982 | 0.4982 | win |
| psychology | 0 | 83 | 79 | 0.0 | 0.0851 | 0.11 | 0.11 | 0.11 | win |
| psychology | 0 | 84 | 104 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 0 | 85 | 84 | 0.0 | 0.301 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 86 | 71 | 0.6448 | 0.8922 | 0.8922 | 0.8922 | 0.24739999999999995 | win |
| psychology | 0 | 87 | 65 | 0.3562 | 0.0 | 0.3333 | 0.3562 | 0.0 | tie |
| psychology | 0 | 88 | 138 | 0.0 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | win |
| psychology | 0 | 89 | 71 | 0.0 | 0.0 | 0.0 | 0.2641 | 0.2641 | win |
| psychology | 0 | 90 | 187 | 0.0 | 0.3333 | 0.3333 | 0.3333 | 0.3333 | win |
| psychology | 0 | 91 | 124 | 0.3299 | 0.7726 | 0.6422 | 0.6476 | 0.3176999999999999 | win |
| psychology | 0 | 92 | 89 | 0.0 | 0.2798 | 0.697 | 0.9021 | 0.9021 | win |
| psychology | 0 | 93 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 94 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 95 | 80 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| psychology | 0 | 96 | 73 | 0.0 | 0.8316 | 1.0 | 0.9197 | 0.9197 | win |
| psychology | 0 | 97 | 141 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 98 | 220 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 99 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 0 | 100 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 0 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 1 | 42 | 0.4986 | 0.7936 | 0.7968 | 0.8604 | 0.36180000000000007 | win |
| psychology | 1 | 2 | 187 | 0.0 | 0.2891 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 3 | 88 | 0.0 | 0.4911 | 0.8066 | 0.6934 | 0.6934 | win |
| psychology | 1 | 4 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 5 | 340 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 6 | 134 | 0.1952 | 0.1952 | 0.1952 | 0.1952 | 0.0 | tie |
| psychology | 1 | 7 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 8 | 115 | 0.0 | 0.3155 | 0.3562 | 0.3869 | 0.3869 | win |
| psychology | 1 | 9 | 78 | 0.188 | 0.6479 | 0.6479 | 0.7211 | 0.5330999999999999 | win |
| psychology | 1 | 10 | 86 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 11 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 12 | 52 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 1 | 13 | 43 | 0.2051 | 0.1884 | 0.3156 | 0.313 | 0.1079 | win |
| psychology | 1 | 14 | 89 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 15 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 16 | 64 | 0.0 | 0.5706 | 0.5706 | 0.5013 | 0.5013 | win |
| psychology | 1 | 17 | 113 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 18 | 40 | 0.1303 | 0.8697 | 0.8697 | 0.8364 | 0.7061000000000001 | win |
| psychology | 1 | 19 | 53 | 0.9829 | 0.9829 | 0.9829 | 0.9709 | -0.01200000000000001 | loss |
| psychology | 1 | 20 | 176 | 0.0 | 0.3869 | 0.6131 | 0.2641 | 0.2641 | win |
| psychology | 1 | 21 | 321 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 22 | 257 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 24 | 106 | 0.0 | 0.0 | 0.3562 | 0.4307 | 0.4307 | win |
| psychology | 1 | 25 | 82 | 0.2641 | 0.6131 | 0.3869 | 0.3869 | 0.12280000000000002 | win |
| psychology | 1 | 26 | 138 | 0.0 | 0.3562 | 0.4307 | 0.4307 | 0.4307 | win |
| psychology | 1 | 27 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 28 | 289 | 0.0 | 0.1564 | 0.1413 | 0.0 | 0.0 | tie |
| psychology | 1 | 29 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 30 | 81 | 0.9177 | 0.9829 | 0.9829 | 1.0 | 0.08230000000000004 | win |
| psychology | 1 | 31 | 171 | 0.2346 | 0.906 | 0.906 | 0.906 | 0.6714 | win |
| psychology | 1 | 32 | 146 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 33 | 132 | 0.0 | 0.5 | 0.6309 | 0.6309 | 0.6309 | win |
| psychology | 1 | 34 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 35 | 186 | 0.2489 | 0.89 | 0.9149 | 0.9149 | 0.666 | win |
| psychology | 1 | 36 | 50 | 0.0 | 0.1934 | 0.1846 | 0.0 | 0.0 | tie |
| psychology | 1 | 37 | 148 | 0.0 | 0.2579 | 0.433 | 0.433 | 0.433 | win |
| psychology | 1 | 38 | 73 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 1 | 39 | 32 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 40 | 45 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| psychology | 1 | 41 | 32 | 0.1357 | 0.2021 | 0.2021 | 0.2021 | 0.06640000000000001 | win |
| psychology | 1 | 42 | 137 | 0.3149 | 0.5959 | 0.5959 | 0.5959 | 0.28099999999999997 | win |
| psychology | 1 | 43 | 109 | 0.0 | 0.2641 | 0.3869 | 0.6509 | 0.6509 | win |
| psychology | 1 | 44 | 215 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 45 | 64 | 0.0 | 0.0 | 0.1934 | 0.1934 | 0.1934 | win |
| psychology | 1 | 46 | 77 | 0.0694 | 0.2201 | 0.2201 | 0.2201 | 0.1507 | win |
| psychology | 1 | 47 | 86 | 0.0 | 0.7215 | 0.9364 | 0.9364 | 0.9364 | win |
| psychology | 1 | 48 | 29 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 1 | 49 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 50 | 198 | 0.0 | 0.0663 | 0.0636 | 0.0663 | 0.0663 | win |
| psychology | 1 | 51 | 44 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 1 | 52 | 152 | 0.0 | 0.4307 | 1.0 | 1.0 | 1.0 | win |
| psychology | 1 | 53 | 86 | 0.0 | 0.0 | 0.3333 | 0.3869 | 0.3869 | win |
| psychology | 1 | 54 | 179 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 55 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 56 | 187 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 57 | 74 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| psychology | 1 | 58 | 137 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 59 | 162 | 0.7668 | 0.8319 | 0.8319 | 0.8319 | 0.06509999999999994 | win |
| psychology | 1 | 60 | 126 | 0.0 | 0.3638 | 0.4415 | 0.4144 | 0.4144 | win |
| psychology | 1 | 61 | 96 | 0.8772 | 0.8772 | 0.9197 | 0.9197 | 0.04249999999999998 | win |
| psychology | 1 | 62 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 63 | 100 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 64 | 46 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 65 | 73 | 0.0 | 0.107 | 0.098 | 0.1696 | 0.1696 | win |
| psychology | 1 | 66 | 143 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 1 | 67 | 90 | 0.1772 | 0.4825 | 0.6241 | 0.8772 | 0.7 | win |
| psychology | 1 | 68 | 43 | 0.3333 | 0.6309 | 0.6309 | 0.6309 | 0.29760000000000003 | win |
| psychology | 1 | 69 | 36 | 1.0 | 1.0 | 0.6309 | 0.6309 | -0.3691 | loss |
| psychology | 1 | 70 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 71 | 191 | 0.0851 | 0.1682 | 0.2368 | 0.2298 | 0.1447 | win |
| psychology | 1 | 72 | 139 | 0.4252 | 0.7273 | 0.7273 | 0.7223 | 0.29710000000000003 | win |
| psychology | 1 | 73 | 181 | 0.0 | 0.3333 | 0.5 | 1.0 | 1.0 | win |
| psychology | 1 | 74 | 31 | 0.1672 | 0.0 | 0.148 | 0.0 | -0.1672 | loss |
| psychology | 1 | 75 | 121 | 0.0 | 0.0 | 0.3562 | 0.3562 | 0.3562 | win |
| psychology | 1 | 76 | 117 | 0.0 | 0.2466 | 0.5142 | 0.4506 | 0.4506 | win |
| psychology | 1 | 77 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 78 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 79 | 135 | 0.0 | 0.5 | 0.6309 | 1.0 | 1.0 | win |
| psychology | 1 | 80 | 160 | 0.0 | 0.6309 | 0.5 | 0.5 | 0.5 | win |
| psychology | 1 | 81 | 61 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 1 | 82 | 63 | 0.0 | 0.3836 | 0.4982 | 0.4776 | 0.4776 | win |
| psychology | 1 | 83 | 79 | 0.0 | 0.0 | 0.0948 | 0.11 | 0.11 | win |
| psychology | 1 | 84 | 104 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 1 | 85 | 84 | 0.0 | 0.0 | 0.3155 | 0.3333 | 0.3333 | win |
| psychology | 1 | 86 | 71 | 0.6448 | 0.8922 | 0.8922 | 0.8922 | 0.24739999999999995 | win |
| psychology | 1 | 87 | 65 | 0.3562 | 0.3333 | 0.4307 | 0.5 | 0.14379999999999998 | win |
| psychology | 1 | 88 | 138 | 0.0 | 0.6309 | 0.6309 | 1.0 | 1.0 | win |
| psychology | 1 | 89 | 71 | 0.0 | 0.0 | 0.2372 | 0.3066 | 0.3066 | win |
| psychology | 1 | 90 | 187 | 0.0 | 0.2891 | 0.3333 | 0.3333 | 0.3333 | win |
| psychology | 1 | 91 | 124 | 0.3299 | 0.8068 | 0.6266 | 0.6266 | 0.2967 | win |
| psychology | 1 | 92 | 89 | 0.0 | 0.2798 | 0.8341 | 0.9084 | 0.9084 | win |
| psychology | 1 | 93 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 94 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 95 | 80 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| psychology | 1 | 96 | 73 | 0.0 | 0.3869 | 0.8503 | 0.8772 | 0.8772 | win |
| psychology | 1 | 97 | 141 | 0.0 | 0.1389 | 0.0636 | 0.0 | 0.0 | tie |
| psychology | 1 | 98 | 220 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 99 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 1 | 100 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 0 | 84 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 1 | 42 | 0.4986 | 0.6683 | 0.6937 | 0.7126 | 0.21400000000000002 | win |
| psychology | 2 | 2 | 187 | 0.0 | 0.3869 | 0.3869 | 0.3869 | 0.3869 | win |
| psychology | 2 | 3 | 88 | 0.0 | 0.3956 | 0.4685 | 0.5803 | 0.5803 | win |
| psychology | 2 | 4 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 5 | 340 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 6 | 134 | 0.1952 | 0.1952 | 0.1952 | 0.1952 | 0.0 | tie |
| psychology | 2 | 7 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 8 | 115 | 0.0 | 0.0 | 0.3869 | 0.4307 | 0.4307 | win |
| psychology | 2 | 9 | 78 | 0.188 | 0.7928 | 0.7211 | 0.7277 | 0.5397000000000001 | win |
| psychology | 2 | 10 | 86 | 0.0 | 0.0 | 0.0 | 0.1413 | 0.1413 | win |
| psychology | 2 | 11 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 12 | 52 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 2 | 13 | 43 | 0.2051 | 0.1799 | 0.2436 | 0.1799 | -0.0252 | loss |
| psychology | 2 | 14 | 89 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 15 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 16 | 64 | 0.0 | 0.4556 | 0.5706 | 0.6509 | 0.6509 | win |
| psychology | 2 | 17 | 113 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 18 | 40 | 0.1303 | 0.8418 | 0.8364 | 0.8069 | 0.6766 | win |
| psychology | 2 | 19 | 53 | 0.9829 | 1.0 | 1.0 | 1.0 | 0.017100000000000004 | win |
| psychology | 2 | 20 | 176 | 0.0 | 0.0 | 0.2372 | 0.2641 | 0.2641 | win |
| psychology | 2 | 21 | 321 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 22 | 257 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 23 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 24 | 106 | 0.0 | 0.3155 | 0.3333 | 0.3562 | 0.3562 | win |
| psychology | 2 | 25 | 82 | 0.2641 | 0.6131 | 0.6131 | 0.6131 | 0.349 | win |
| psychology | 2 | 26 | 138 | 0.0 | 0.3333 | 0.3869 | 0.3869 | 0.3869 | win |
| psychology | 2 | 27 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 28 | 289 | 0.0 | 0.0 | 0.0 | 0.1357 | 0.1357 | win |
| psychology | 2 | 29 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 30 | 81 | 0.9177 | 1.0 | 1.0 | 0.9829 | 0.06520000000000004 | win |
| psychology | 2 | 31 | 171 | 0.2346 | 0.906 | 0.906 | 0.906 | 0.6714 | win |
| psychology | 2 | 32 | 146 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 33 | 132 | 0.0 | 0.4307 | 0.6309 | 1.0 | 1.0 | win |
| psychology | 2 | 34 | 150 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 35 | 186 | 0.2489 | 0.8611 | 0.8611 | 0.8611 | 0.6122 | win |
| psychology | 2 | 36 | 50 | 0.0 | 0.0 | 0.1772 | 0.1846 | 0.1846 | win |
| psychology | 2 | 37 | 148 | 0.0 | 0.0694 | 0.2182 | 0.3215 | 0.3215 | win |
| psychology | 2 | 38 | 73 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 2 | 39 | 32 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 40 | 45 | 0.0 | 0.3869 | 0.3869 | 0.6131 | 0.6131 | win |
| psychology | 2 | 41 | 32 | 0.1357 | 0.2021 | 0.2021 | 0.2021 | 0.06640000000000001 | win |
| psychology | 2 | 42 | 137 | 0.3149 | 0.3437 | 0.4986 | 0.4284 | 0.11349999999999999 | win |
| psychology | 2 | 43 | 109 | 0.0 | 0.3066 | 0.6053 | 0.6509 | 0.6509 | win |
| psychology | 2 | 44 | 215 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 45 | 64 | 0.0 | 0.1846 | 0.1934 | 0.2184 | 0.2184 | win |
| psychology | 2 | 46 | 77 | 0.0694 | 0.2201 | 0.2863 | 0.3052 | 0.2358 | win |
| psychology | 2 | 47 | 86 | 0.0 | 0.8604 | 0.8643 | 0.8007 | 0.8007 | win |
| psychology | 2 | 48 | 29 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 2 | 49 | 160 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 50 | 198 | 0.0 | 0.0636 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 51 | 44 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 2 | 52 | 152 | 0.0 | 0.6309 | 1.0 | 0.6309 | 0.6309 | win |
| psychology | 2 | 53 | 86 | 0.0 | 0.0 | 0.4307 | 0.4307 | 0.4307 | win |
| psychology | 2 | 54 | 179 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 55 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 56 | 187 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 57 | 74 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| psychology | 2 | 58 | 137 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 59 | 162 | 0.7668 | 0.8838 | 0.8768 | 0.8712 | 0.10439999999999994 | win |
| psychology | 2 | 60 | 126 | 0.0 | 0.3973 | 0.4144 | 0.3973 | 0.3973 | win |
| psychology | 2 | 61 | 96 | 0.8772 | 0.9197 | 0.9197 | 0.9197 | 0.04249999999999998 | win |
| psychology | 2 | 62 | 107 | 0.0 | 0.0 | 0.0 | 0.2891 | 0.2891 | win |
| psychology | 2 | 63 | 100 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 64 | 46 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 65 | 73 | 0.0 | 0.1021 | 0.2904 | 0.2826 | 0.2826 | win |
| psychology | 2 | 66 | 143 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 2 | 67 | 90 | 0.1772 | 0.9197 | 0.9197 | 0.6241 | 0.44689999999999996 | win |
| psychology | 2 | 68 | 43 | 0.3333 | 0.5 | 0.4307 | 0.3869 | 0.053600000000000037 | win |
| psychology | 2 | 69 | 36 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 2 | 70 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 71 | 191 | 0.0851 | 0.1682 | 0.1585 | 0.2154 | 0.13030000000000003 | win |
| psychology | 2 | 72 | 139 | 0.4252 | 0.7156 | 0.7156 | 0.7223 | 0.29710000000000003 | win |
| psychology | 2 | 73 | 181 | 0.0 | 0.2891 | 0.3869 | 1.0 | 1.0 | win |
| psychology | 2 | 74 | 31 | 0.1672 | 0.0 | 0.0 | 0.0 | -0.1672 | loss |
| psychology | 2 | 75 | 121 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 76 | 117 | 0.0 | 0.2547 | 0.3471 | 0.3597 | 0.3597 | win |
| psychology | 2 | 77 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 78 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 79 | 135 | 0.0 | 0.5 | 0.6309 | 0.5 | 0.5 | win |
| psychology | 2 | 80 | 160 | 0.0 | 0.6309 | 1.0 | 0.6309 | 0.6309 | win |
| psychology | 2 | 81 | 61 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 2 | 82 | 63 | 0.0 | 0.3836 | 0.3836 | 0.3836 | 0.3836 | win |
| psychology | 2 | 83 | 79 | 0.0 | 0.0734 | 0.0948 | 0.11 | 0.11 | win |
| psychology | 2 | 84 | 104 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| psychology | 2 | 85 | 84 | 0.0 | 0.6309 | 1.0 | 0.6309 | 0.6309 | win |
| psychology | 2 | 86 | 71 | 0.6448 | 0.8922 | 0.8922 | 0.8829 | 0.23809999999999998 | win |
| psychology | 2 | 87 | 65 | 0.3562 | 0.0 | 0.3869 | 0.3869 | 0.030700000000000005 | win |
| psychology | 2 | 88 | 138 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| psychology | 2 | 89 | 71 | 0.0 | 0.1772 | 0.2372 | 0.1934 | 0.1934 | win |
| psychology | 2 | 90 | 187 | 0.0 | 0.3562 | 0.3562 | 0.3333 | 0.3333 | win |
| psychology | 2 | 91 | 124 | 0.3299 | 0.7539 | 0.5723 | 0.6174 | 0.2874999999999999 | win |
| psychology | 2 | 92 | 89 | 0.0 | 0.3728 | 0.8727 | 0.9084 | 0.9084 | win |
| psychology | 2 | 93 | 139 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 94 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 95 | 80 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| psychology | 2 | 96 | 73 | 0.0 | 0.6131 | 0.8066 | 0.8772 | 0.8772 | win |
| psychology | 2 | 97 | 141 | 0.0 | 0.0636 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 98 | 220 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 99 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| psychology | 2 | 100 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 0 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 1 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 2 | 1183 | 0.0 | 0.3867 | 0.7668 | 0.8319 | 0.8319 | win |
| robotics | 0 | 3 | 81 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 4 | 221 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 5 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 6 | 66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 7 | 572 | 0.1993 | 0.3964 | 0.4537 | 0.469 | 0.26969999999999994 | win |
| robotics | 0 | 8 | 62 | 0.0 | 0.3072 | 0.3072 | 0.3854 | 0.3854 | win |
| robotics | 0 | 9 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 10 | 61 | 0.0 | 0.137 | 0.1635 | 0.0734 | 0.0734 | win |
| robotics | 0 | 11 | 108 | 0.0 | 0.0 | 0.0 | 0.2891 | 0.2891 | win |
| robotics | 0 | 12 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 13 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 14 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 15 | 38 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 16 | 75 | 0.1834 | 0.8415 | 0.7656 | 0.6285 | 0.44509999999999994 | win |
| robotics | 0 | 17 | 286 | 0.4413 | 0.4413 | 0.4522 | 0.4522 | 0.010899999999999965 | win |
| robotics | 0 | 18 | 133 | 0.0 | 0.1934 | 0.3066 | 0.3066 | 0.3066 | win |
| robotics | 0 | 19 | 144 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 20 | 259 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 21 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 22 | 151 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 23 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 24 | 67 | 0.0734 | 0.0 | 0.0 | 0.0 | -0.0734 | loss |
| robotics | 0 | 25 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 26 | 157 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 27 | 144 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| robotics | 0 | 28 | 102 | 0.0 | 0.0 | 0.1772 | 0.1934 | 0.1934 | win |
| robotics | 0 | 29 | 202 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 30 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 31 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 32 | 81 | 0.0 | 0.1952 | 0.5414 | 0.5294 | 0.5294 | win |
| robotics | 0 | 33 | 109 | 0.0 | 0.3066 | 0.2184 | 0.2372 | 0.2372 | win |
| robotics | 0 | 34 | 67 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 35 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 36 | 213 | 0.0 | 0.6131 | 0.9197 | 1.0 | 1.0 | win |
| robotics | 0 | 37 | 110 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 38 | 85 | 0.3665 | 0.3728 | 0.3812 | 0.4123 | 0.04580000000000001 | win |
| robotics | 0 | 39 | 78 | 0.1682 | 0.3996 | 0.2489 | 0.2489 | 0.08070000000000002 | win |
| robotics | 0 | 40 | 353 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 41 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 42 | 230 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 43 | 121 | 0.3616 | 0.7041 | 0.5311 | 0.5278 | 0.16620000000000007 | win |
| robotics | 0 | 44 | 133 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 45 | 350 | 0.2641 | 0.2372 | 0.2641 | 0.2641 | 0.0 | tie |
| robotics | 0 | 46 | 61 | 0.0 | 0.2891 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 47 | 364 | 0.0 | 0.2811 | 0.7877 | 0.676 | 0.676 | win |
| robotics | 0 | 48 | 1012 | 0.6131 | 0.2372 | 0.1772 | 0.0 | -0.6131 | loss |
| robotics | 0 | 49 | 34 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 0 | 50 | 65 | 0.1546 | 0.4768 | 0.4131 | 0.4288 | 0.2742 | win |
| robotics | 0 | 51 | 43 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 52 | 119 | 0.0 | 0.3869 | 1.0 | 0.5 | 0.5 | win |
| robotics | 0 | 53 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 54 | 136 | 0.098 | 0.0 | 0.0 | 0.0 | -0.098 | loss |
| robotics | 0 | 55 | 488 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 56 | 202 | 0.3155 | 0.6309 | 1.0 | 0.6309 | 0.3154 | win |
| robotics | 0 | 57 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 58 | 1635 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 59 | 109 | 0.0 | 0.3012 | 0.1584 | 0.142 | 0.142 | win |
| robotics | 0 | 60 | 149 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 61 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 62 | 847 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 63 | 73 | 1.0 | 0.6309 | 0.6309 | 0.6309 | -0.3691 | loss |
| robotics | 0 | 64 | 114 | 0.4415 | 0.5205 | 0.5135 | 0.5079 | 0.06640000000000001 | win |
| robotics | 0 | 65 | 383 | 0.0 | 0.301 | 0.301 | 0.3155 | 0.3155 | win |
| robotics | 0 | 66 | 173 | 0.0694 | 0.1428 | 0.137 | 0.2064 | 0.137 | win |
| robotics | 0 | 67 | 117 | 0.3562 | 0.0 | 0.0 | 0.4307 | 0.07450000000000001 | win |
| robotics | 0 | 68 | 90 | 0.4 | 0.5836 | 0.5424 | 0.5271 | 0.1271 | win |
| robotics | 0 | 69 | 543 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 70 | 366 | 0.2685 | 0.2807 | 0.4371 | 0.2749 | 0.006399999999999961 | win |
| robotics | 0 | 71 | 474 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| robotics | 0 | 72 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 73 | 90 | 0.0 | 0.6168 | 0.5174 | 0.5068 | 0.5068 | win |
| robotics | 0 | 74 | 237 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 75 | 73 | 0.525 | 0.5 | 0.6241 | 0.6241 | 0.09909999999999997 | win |
| robotics | 0 | 76 | 629 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 77 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 78 | 150 | 0.2443 | 0.1131 | 0.0 | 0.0 | -0.2443 | loss |
| robotics | 0 | 79 | 154 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 80 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 81 | 161 | 0.0 | 0.1357 | 0.1413 | 0.1413 | 0.1413 | win |
| robotics | 0 | 82 | 449 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 83 | 227 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 84 | 763 | 0.1428 | 0.2966 | 0.3188 | 0.4537 | 0.31089999999999995 | win |
| robotics | 0 | 85 | 321 | 0.0 | 0.0 | 0.1391 | 0.2856 | 0.2856 | win |
| robotics | 0 | 86 | 183 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 87 | 40 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 88 | 128 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 89 | 1515 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 90 | 63 | 0.1389 | 0.3149 | 0.3031 | 0.2686 | 0.1297 | win |
| robotics | 0 | 91 | 152 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| robotics | 0 | 92 | 30 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 0 | 93 | 336 | 0.3026 | 0.581 | 0.6013 | 0.581 | 0.2784 | win |
| robotics | 0 | 94 | 61 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 0 | 95 | 86 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 96 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 97 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 0 | 98 | 180 | 0.0 | 0.0 | 0.1357 | 0.2977 | 0.2977 | win |
| robotics | 0 | 99 | 107 | 0.0 | 0.3333 | 1.0 | 1.0 | 1.0 | win |
| robotics | 0 | 100 | 195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 0 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 1 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 2 | 1183 | 0.0 | 0.243 | 0.7095 | 0.8319 | 0.8319 | win |
| robotics | 1 | 3 | 81 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 4 | 221 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 5 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 6 | 66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 7 | 572 | 0.1993 | 0.2115 | 0.4249 | 0.469 | 0.26969999999999994 | win |
| robotics | 1 | 8 | 62 | 0.0 | 0.1391 | 0.2856 | 0.5414 | 0.5414 | win |
| robotics | 1 | 9 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 10 | 61 | 0.0 | 0.1834 | 0.1635 | 0.1635 | 0.1635 | win |
| robotics | 1 | 11 | 108 | 0.0 | 0.0 | 0.0 | 0.3562 | 0.3562 | win |
| robotics | 1 | 12 | 162 | 0.0 | 0.0867 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 13 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 14 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 15 | 38 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 16 | 75 | 0.1834 | 0.7538 | 0.6321 | 0.6214 | 0.43799999999999994 | win |
| robotics | 1 | 17 | 286 | 0.4413 | 0.4522 | 0.4522 | 0.4522 | 0.010899999999999965 | win |
| robotics | 1 | 18 | 133 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 19 | 144 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 20 | 259 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 21 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 22 | 151 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 23 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 24 | 67 | 0.0734 | 0.0 | 0.0 | 0.0 | -0.0734 | loss |
| robotics | 1 | 25 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 26 | 157 | 0.0 | 0.0911 | 0.0911 | 0.1009 | 0.1009 | win |
| robotics | 1 | 27 | 144 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| robotics | 1 | 28 | 102 | 0.0 | 0.0 | 0.1772 | 0.0 | 0.0 | tie |
| robotics | 1 | 29 | 202 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 30 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 31 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 32 | 81 | 0.0 | 0.1391 | 0.1301 | 0.1391 | 0.1391 | win |
| robotics | 1 | 33 | 109 | 0.0 | 0.2372 | 0.2044 | 0.2044 | 0.2044 | win |
| robotics | 1 | 34 | 67 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 35 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 36 | 213 | 0.0 | 0.6131 | 0.6131 | 0.9197 | 0.9197 | win |
| robotics | 1 | 37 | 110 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 38 | 85 | 0.3665 | 0.3812 | 0.3812 | 0.3728 | 0.006300000000000028 | win |
| robotics | 1 | 39 | 78 | 0.1682 | 0.2903 | 0.2809 | 0.1682 | 0.0 | tie |
| robotics | 1 | 40 | 353 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 41 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 42 | 230 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 43 | 121 | 0.3616 | 0.535 | 0.3812 | 0.3812 | 0.019600000000000006 | win |
| robotics | 1 | 44 | 133 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 45 | 350 | 0.2641 | 0.2641 | 0.3869 | 0.6131 | 0.349 | win |
| robotics | 1 | 46 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 47 | 364 | 0.0 | 0.3633 | 0.7668 | 0.9178 | 0.9178 | win |
| robotics | 1 | 48 | 1012 | 0.6131 | 0.2184 | 0.0 | 0.0 | -0.6131 | loss |
| robotics | 1 | 49 | 34 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 1 | 50 | 65 | 0.1546 | 0.5101 | 0.6178 | 0.537 | 0.3824000000000001 | win |
| robotics | 1 | 51 | 43 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 52 | 119 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 53 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 54 | 136 | 0.098 | 0.1131 | 0.1208 | 0.098 | 0.0 | tie |
| robotics | 1 | 55 | 488 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 56 | 202 | 0.3155 | 0.301 | 0.0 | 0.0 | -0.3155 | loss |
| robotics | 1 | 57 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 58 | 1635 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 59 | 109 | 0.0 | 0.0694 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 60 | 149 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 61 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 62 | 847 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 63 | 73 | 1.0 | 1.0 | 0.6309 | 0.6309 | -0.3691 | loss |
| robotics | 1 | 64 | 114 | 0.4415 | 0.5856 | 0.5205 | 0.3904 | -0.05109999999999998 | loss |
| robotics | 1 | 65 | 383 | 0.0 | 0.3333 | 0.5 | 0.4307 | 0.4307 | win |
| robotics | 1 | 66 | 173 | 0.0694 | 0.0 | 0.1299 | 0.1299 | 0.060499999999999984 | win |
| robotics | 1 | 67 | 117 | 0.3562 | 0.0 | 0.3333 | 0.5 | 0.14379999999999998 | win |
| robotics | 1 | 68 | 90 | 0.4 | 0.7273 | 0.782 | 0.7788 | 0.3788 | win |
| robotics | 1 | 69 | 543 | 0.0 | 0.0 | 0.0 | 0.0837 | 0.0837 | win |
| robotics | 1 | 70 | 366 | 0.2685 | 0.3478 | 0.446 | 0.2749 | 0.006399999999999961 | win |
| robotics | 1 | 71 | 474 | 0.5 | 0.6309 | 1.0 | 0.6309 | 0.13090000000000002 | win |
| robotics | 1 | 72 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 73 | 90 | 0.0 | 0.5389 | 0.6275 | 0.6325 | 0.6325 | win |
| robotics | 1 | 74 | 237 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 75 | 73 | 0.525 | 0.6241 | 0.6934 | 0.6934 | 0.1684 | win |
| robotics | 1 | 76 | 629 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 77 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 78 | 150 | 0.2443 | 0.1696 | 0.1696 | 0.1312 | -0.11309999999999998 | loss |
| robotics | 1 | 79 | 154 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 80 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 81 | 161 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 82 | 449 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 83 | 227 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 84 | 763 | 0.1428 | 0.233 | 0.4073 | 0.4153 | 0.27249999999999996 | win |
| robotics | 1 | 85 | 321 | 0.0 | 0.0 | 0.1301 | 0.0 | 0.0 | tie |
| robotics | 1 | 86 | 183 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 87 | 40 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 88 | 128 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 89 | 1515 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 90 | 63 | 0.1389 | 0.2533 | 0.2494 | 0.2208 | 0.0819 | win |
| robotics | 1 | 91 | 152 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| robotics | 1 | 92 | 30 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 1 | 93 | 336 | 0.3026 | 0.4935 | 0.4935 | 0.4539 | 0.15130000000000005 | win |
| robotics | 1 | 94 | 61 | 0.6309 | 1.0 | 0.6309 | 0.6309 | 0.0 | tie |
| robotics | 1 | 95 | 86 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 96 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 97 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 1 | 98 | 180 | 0.0 | 0.1672 | 0.3228 | 0.3378 | 0.3378 | win |
| robotics | 1 | 99 | 107 | 0.0 | 0.301 | 1.0 | 1.0 | 1.0 | win |
| robotics | 1 | 100 | 195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 0 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 1 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 2 | 1183 | 0.0 | 0.3797 | 0.7366 | 0.8319 | 0.8319 | win |
| robotics | 2 | 3 | 81 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 4 | 221 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 5 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 6 | 66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 7 | 572 | 0.1993 | 0.4537 | 0.606 | 0.6137 | 0.4144 | win |
| robotics | 2 | 8 | 62 | 0.0 | 0.2901 | 0.3342 | 0.3854 | 0.3854 | win |
| robotics | 2 | 9 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 10 | 61 | 0.0 | 0.2489 | 0.3152 | 0.1952 | 0.1952 | win |
| robotics | 2 | 11 | 108 | 0.0 | 0.301 | 0.3155 | 0.0 | 0.0 | tie |
| robotics | 2 | 12 | 162 | 0.0 | 0.0867 | 0.2163 | 0.2163 | 0.2163 | win |
| robotics | 2 | 13 | 61 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 14 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 15 | 38 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 16 | 75 | 0.1834 | 0.7421 | 0.6062 | 0.5965 | 0.4131 | win |
| robotics | 2 | 17 | 286 | 0.4413 | 0.4462 | 0.4522 | 0.4522 | 0.010899999999999965 | win |
| robotics | 2 | 18 | 133 | 0.0 | 0.1772 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 19 | 144 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 20 | 259 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 21 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 22 | 151 | 0.0 | 0.3869 | 0.3155 | 0.0 | 0.0 | tie |
| robotics | 2 | 23 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 24 | 67 | 0.0734 | 0.0 | 0.0 | 0.0 | -0.0734 | loss |
| robotics | 2 | 25 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 26 | 157 | 0.0 | 0.0 | 0.0875 | 0.0875 | 0.0875 | win |
| robotics | 2 | 27 | 144 | 0.5013 | 1.0 | 1.0 | 1.0 | 0.49870000000000003 | win |
| robotics | 2 | 28 | 102 | 0.0 | 0.2044 | 0.2044 | 0.1934 | 0.1934 | win |
| robotics | 2 | 29 | 202 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 30 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 31 | 74 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 32 | 81 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 33 | 109 | 0.0 | 0.0 | 0.2184 | 0.2184 | 0.2184 | win |
| robotics | 2 | 34 | 67 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 35 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 36 | 213 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| robotics | 2 | 37 | 110 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 38 | 85 | 0.3665 | 0.3933 | 0.3933 | 0.3933 | 0.02679999999999999 | win |
| robotics | 2 | 39 | 78 | 0.1682 | 0.3125 | 0.224 | 0.1732 | 0.0050000000000000044 | win |
| robotics | 2 | 40 | 353 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 41 | 88 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 42 | 230 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 43 | 121 | 0.3616 | 0.3812 | 0.3933 | 0.3933 | 0.031700000000000006 | win |
| robotics | 2 | 44 | 133 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 45 | 350 | 0.2641 | 0.2372 | 0.2641 | 0.2641 | 0.0 | tie |
| robotics | 2 | 46 | 61 | 0.0 | 0.3562 | 0.3562 | 0.301 | 0.301 | win |
| robotics | 2 | 47 | 364 | 0.0 | 0.2983 | 0.6714 | 0.9178 | 0.9178 | win |
| robotics | 2 | 48 | 1012 | 0.6131 | 0.2641 | 0.0 | 0.0 | -0.6131 | loss |
| robotics | 2 | 49 | 34 | 0.6309 | 1.0 | 1.0 | 0.5 | -0.13090000000000002 | loss |
| robotics | 2 | 50 | 65 | 0.1546 | 0.7257 | 0.5617 | 0.7472 | 0.5926 | win |
| robotics | 2 | 51 | 43 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 52 | 119 | 0.0 | 1.0 | 1.0 | 1.0 | 1.0 | win |
| robotics | 2 | 53 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 54 | 136 | 0.098 | 0.0 | 0.1131 | 0.1021 | 0.0040999999999999925 | win |
| robotics | 2 | 55 | 488 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 56 | 202 | 0.3155 | 0.6309 | 1.0 | 0.6309 | 0.3154 | win |
| robotics | 2 | 57 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 58 | 1635 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 59 | 109 | 0.0 | 0.0 | 0.0636 | 0.0 | 0.0 | tie |
| robotics | 2 | 60 | 149 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 61 | 173 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 62 | 847 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 63 | 73 | 1.0 | 0.6309 | 0.6309 | 0.6309 | -0.3691 | loss |
| robotics | 2 | 64 | 114 | 0.4415 | 0.5414 | 0.3904 | 0.3904 | -0.05109999999999998 | loss |
| robotics | 2 | 65 | 383 | 0.0 | 0.3869 | 0.5 | 0.301 | 0.301 | win |
| robotics | 2 | 66 | 173 | 0.0694 | 0.0663 | 0.1428 | 0.1299 | 0.060499999999999984 | win |
| robotics | 2 | 67 | 117 | 0.3562 | 0.0 | 0.3869 | 0.6309 | 0.2747 | win |
| robotics | 2 | 68 | 90 | 0.4 | 0.5837 | 0.5271 | 0.5934 | 0.19340000000000002 | win |
| robotics | 2 | 69 | 543 | 0.0 | 0.0 | 0.0741 | 0.1012 | 0.1012 | win |
| robotics | 2 | 70 | 366 | 0.2685 | 0.2774 | 0.441 | 0.2749 | 0.006399999999999961 | win |
| robotics | 2 | 71 | 474 | 0.5 | 0.5 | 0.0 | 0.0 | -0.5 | loss |
| robotics | 2 | 72 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 73 | 90 | 0.0 | 0.5474 | 0.5836 | 0.6325 | 0.6325 | win |
| robotics | 2 | 74 | 237 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 75 | 73 | 0.525 | 0.6934 | 0.6934 | 0.6934 | 0.1684 | win |
| robotics | 2 | 76 | 629 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 77 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 78 | 150 | 0.2443 | 0.0 | 0.0 | 0.0 | -0.2443 | loss |
| robotics | 2 | 79 | 154 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 80 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 81 | 161 | 0.0 | 0.1815 | 0.1564 | 0.148 | 0.148 | win |
| robotics | 2 | 82 | 449 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 83 | 227 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 84 | 763 | 0.1428 | 0.2494 | 0.2583 | 0.29 | 0.14719999999999997 | win |
| robotics | 2 | 85 | 321 | 0.0 | 0.0 | 0.1391 | 0.2463 | 0.2463 | win |
| robotics | 2 | 86 | 183 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 87 | 40 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 88 | 128 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 89 | 1515 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 90 | 63 | 0.1389 | 0.11 | 0.2895 | 0.2895 | 0.15059999999999998 | win |
| robotics | 2 | 91 | 152 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| robotics | 2 | 92 | 30 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| robotics | 2 | 93 | 336 | 0.3026 | 0.4329 | 0.4935 | 0.4935 | 0.19090000000000001 | win |
| robotics | 2 | 94 | 61 | 0.6309 | 1.0 | 0.6309 | 0.6309 | 0.0 | tie |
| robotics | 2 | 95 | 86 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 96 | 129 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 97 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| robotics | 2 | 98 | 180 | 0.0 | 0.1357 | 0.1413 | 0.1672 | 0.1672 | win |
| robotics | 2 | 99 | 107 | 0.0 | 0.5 | 1.0 | 1.0 | 1.0 | win |
| robotics | 2 | 100 | 195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 0 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 1 | 125 | 0.0 | 0.1772 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 2 | 75 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 3 | 87 | 0.3869 | 0.3869 | 0.8316 | 0.8503 | 0.4633999999999999 | win |
| stackoverflow | 0 | 4 | 266 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 5 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 6 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 7 | 168 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 8 | 173 | 0.3267 | 0.6812 | 0.6974 | 0.7849 | 0.45820000000000005 | win |
| stackoverflow | 0 | 9 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 10 | 252 | 0.0 | 0.0827 | 0.0 | 0.0795 | 0.0795 | win |
| stackoverflow | 0 | 11 | 166 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 12 | 46 | 0.3715 | 0.5549 | 0.5549 | 0.5549 | 0.18339999999999995 | win |
| stackoverflow | 0 | 13 | 222 | 0.0 | 0.0 | 0.2021 | 0.1672 | 0.1672 | win |
| stackoverflow | 0 | 14 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 15 | 244 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 16 | 125 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 0 | 17 | 182 | 0.0 | 0.1232 | 0.1391 | 0.151 | 0.151 | win |
| stackoverflow | 0 | 18 | 156 | 0.0837 | 0.0708 | 0.1651 | 0.1959 | 0.1122 | win |
| stackoverflow | 0 | 19 | 233 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 20 | 59 | 0.0 | 0.0 | 0.1772 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 21 | 356 | 0.0 | 0.4197 | 0.5842 | 0.6753 | 0.6753 | win |
| stackoverflow | 0 | 22 | 131 | 0.0 | 0.098 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 23 | 126 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 24 | 250 | 0.0 | 0.2372 | 0.3869 | 0.6131 | 0.6131 | win |
| stackoverflow | 0 | 25 | 90 | 0.0 | 0.2021 | 0.4776 | 0.4018 | 0.4018 | win |
| stackoverflow | 0 | 26 | 153 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 27 | 105 | 0.6053 | 0.5438 | 0.4825 | 0.4825 | -0.12279999999999996 | loss |
| stackoverflow | 0 | 28 | 58 | 0.0 | 0.6714 | 0.7654 | 0.7654 | 0.7654 | win |
| stackoverflow | 0 | 29 | 545 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 30 | 162 | 0.2201 | 0.2201 | 0.2201 | 0.2201 | 0.0 | tie |
| stackoverflow | 0 | 31 | 27 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| stackoverflow | 0 | 32 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 33 | 226 | 0.0 | 0.0 | 0.1754 | 0.0741 | 0.0741 | win |
| stackoverflow | 0 | 34 | 240 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| stackoverflow | 0 | 35 | 276 | 0.0 | 0.0 | 0.0636 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 36 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 37 | 326 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 0 | 38 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 39 | 237 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 40 | 268 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 41 | 113 | 0.4959 | 0.4519 | 0.4035 | 0.2376 | -0.2583 | loss |
| stackoverflow | 0 | 42 | 166 | 0.1413 | 0.0 | 0.0 | 0.0 | -0.1413 | loss |
| stackoverflow | 0 | 43 | 293 | 0.0 | 0.3836 | 0.5531 | 0.5531 | 0.5531 | win |
| stackoverflow | 0 | 44 | 37 | 0.0 | 0.1564 | 0.1672 | 0.1672 | 0.1672 | win |
| stackoverflow | 0 | 45 | 71 | 0.3869 | 0.2372 | 0.2372 | 0.1934 | -0.19350000000000003 | loss |
| stackoverflow | 0 | 46 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 47 | 99 | 0.3869 | 0.6131 | 0.3869 | 0.3869 | 0.0 | tie |
| stackoverflow | 0 | 48 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 49 | 59 | 0.11 | 0.7066 | 0.7008 | 0.7058 | 0.5958 | win |
| stackoverflow | 0 | 50 | 392 | 1.0 | 0.3155 | 0.3155 | 0.2891 | -0.7109 | loss |
| stackoverflow | 0 | 51 | 114 | 0.0 | 0.3392 | 0.3392 | 0.3392 | 0.3392 | win |
| stackoverflow | 0 | 52 | 220 | 0.82 | 0.9505 | 0.9609 | 0.9609 | 0.14090000000000003 | win |
| stackoverflow | 0 | 53 | 67 | 0.906 | 0.6448 | 0.7123 | 0.7123 | -0.19369999999999998 | loss |
| stackoverflow | 0 | 54 | 73 | 0.0 | 0.1078 | 0.1078 | 0.1078 | 0.1078 | win |
| stackoverflow | 0 | 55 | 107 | 0.0 | 0.4307 | 0.6309 | 0.6309 | 0.6309 | win |
| stackoverflow | 0 | 56 | 260 | 0.3221 | 0.7227 | 0.7227 | 0.6992 | 0.37710000000000005 | win |
| stackoverflow | 0 | 57 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 58 | 130 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 59 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 60 | 147 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 61 | 271 | 0.1772 | 0.1846 | 0.0 | 0.0 | -0.1772 | loss |
| stackoverflow | 0 | 62 | 261 | 0.0 | 0.2372 | 0.3869 | 0.5714 | 0.5714 | win |
| stackoverflow | 0 | 63 | 236 | 0.0 | 0.3333 | 0.3869 | 0.4307 | 0.4307 | win |
| stackoverflow | 0 | 64 | 197 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 65 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 66 | 137 | 0.3155 | 0.3562 | 0.5 | 0.6309 | 0.3154 | win |
| stackoverflow | 0 | 67 | 1195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 68 | 122 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 69 | 278 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 70 | 234 | 0.0 | 0.3869 | 1.0 | 0.3869 | 0.3869 | win |
| stackoverflow | 0 | 71 | 102 | 0.0 | 0.499 | 0.4964 | 0.5774 | 0.5774 | win |
| stackoverflow | 0 | 72 | 56 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 0 | 73 | 109 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 74 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 75 | 127 | 0.3869 | 0.8066 | 0.8772 | 0.8316 | 0.4447 | win |
| stackoverflow | 0 | 76 | 95 | 0.0 | 0.1564 | 0.2346 | 0.4693 | 0.4693 | win |
| stackoverflow | 0 | 77 | 113 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 0 | 78 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 79 | 173 | 0.0 | 0.6096 | 0.7537 | 0.7366 | 0.7366 | win |
| stackoverflow | 0 | 80 | 66 | 0.3066 | 0.5714 | 0.6053 | 0.5714 | 0.26480000000000004 | win |
| stackoverflow | 0 | 81 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 82 | 40 | 1.0 | 0.6934 | 0.9197 | 0.9197 | -0.08030000000000004 | loss |
| stackoverflow | 0 | 83 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 84 | 117 | 0.3937 | 0.876 | 0.8829 | 0.8829 | 0.4892 | win |
| stackoverflow | 0 | 85 | 137 | 0.5594 | 0.9021 | 0.9021 | 0.9021 | 0.3427 | win |
| stackoverflow | 0 | 86 | 71 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 87 | 97 | 0.1391 | 0.0 | 0.0 | 0.0 | -0.1391 | loss |
| stackoverflow | 0 | 88 | 81 | 0.3633 | 0.8667 | 0.6375 | 0.6319 | 0.2686 | win |
| stackoverflow | 0 | 89 | 124 | 0.0 | 0.0 | 0.2184 | 0.3066 | 0.3066 | win |
| stackoverflow | 0 | 90 | 159 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 91 | 77 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 92 | 203 | 0.0 | 0.1696 | 0.2669 | 0.2382 | 0.2382 | win |
| stackoverflow | 0 | 93 | 207 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 94 | 237 | 0.0 | 0.0 | 0.1815 | 0.3378 | 0.3378 | win |
| stackoverflow | 0 | 95 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 96 | 344 | 0.0 | 0.1672 | 0.148 | 0.1413 | 0.1413 | win |
| stackoverflow | 0 | 97 | 204 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 98 | 191 | 0.1617 | 0.2085 | 0.2224 | 0.1959 | 0.03419999999999998 | win |
| stackoverflow | 0 | 99 | 144 | 0.9197 | 0.6053 | 0.6934 | 0.3869 | -0.5327999999999999 | loss |
| stackoverflow | 0 | 100 | 229 | 0.2641 | 0.2641 | 0.2372 | 0.2641 | 0.0 | tie |
| stackoverflow | 0 | 101 | 108 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 102 | 113 | 0.0 | 0.2184 | 0.3066 | 0.2641 | 0.2641 | win |
| stackoverflow | 0 | 103 | 206 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | 0.0 | tie |
| stackoverflow | 0 | 104 | 99 | 0.1772 | 0.0 | 0.3066 | 0.3066 | 0.1294 | win |
| stackoverflow | 0 | 105 | 113 | 1.0 | 0.8688 | 0.8688 | 0.8688 | -0.13119999999999998 | loss |
| stackoverflow | 0 | 106 | 63 | 0.2184 | 0.7977 | 0.4911 | 0.4911 | 0.27269999999999994 | win |
| stackoverflow | 0 | 107 | 198 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 0 | 108 | 151 | 0.6762 | 0.6804 | 0.8046 | 0.805 | 0.12880000000000003 | win |
| stackoverflow | 0 | 109 | 250 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 110 | 133 | 0.0 | 0.3155 | 0.3155 | 0.301 | 0.301 | win |
| stackoverflow | 0 | 111 | 402 | 0.1331 | 0.2528 | 0.3012 | 0.2867 | 0.15360000000000001 | win |
| stackoverflow | 0 | 112 | 187 | 0.2032 | 0.7156 | 0.7059 | 0.7859 | 0.5827 | win |
| stackoverflow | 0 | 113 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 114 | 80 | 0.338 | 0.7039 | 0.5307 | 0.5307 | 0.19269999999999993 | win |
| stackoverflow | 0 | 115 | 312 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 0 | 116 | 223 | 0.0 | 0.2346 | 0.2961 | 0.2961 | 0.2961 | win |
| stackoverflow | 1 | 0 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 1 | 125 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 2 | 75 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 3 | 87 | 0.3869 | 0.8503 | 0.8503 | 0.2044 | -0.18250000000000002 | loss |
| stackoverflow | 1 | 4 | 266 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 5 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 6 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 7 | 168 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 8 | 173 | 0.3267 | 0.7929 | 0.7849 | 0.9002 | 0.5735 | win |
| stackoverflow | 1 | 9 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 10 | 252 | 0.0 | 0.0 | 0.0979 | 0.0867 | 0.0867 | win |
| stackoverflow | 1 | 11 | 166 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 12 | 46 | 0.3715 | 0.4671 | 0.5549 | 0.5549 | 0.18339999999999995 | win |
| stackoverflow | 1 | 13 | 222 | 0.0 | 0.1413 | 0.2346 | 0.2346 | 0.2346 | win |
| stackoverflow | 1 | 14 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 15 | 244 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 16 | 125 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 1 | 17 | 182 | 0.0 | 0.0 | 0.0 | 0.1301 | 0.1301 | win |
| stackoverflow | 1 | 18 | 156 | 0.0837 | 0.1651 | 0.2266 | 0.2266 | 0.1429 | win |
| stackoverflow | 1 | 19 | 233 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 20 | 59 | 0.0 | 0.0 | 0.2641 | 0.2641 | 0.2641 | win |
| stackoverflow | 1 | 21 | 356 | 0.0 | 0.6899 | 0.7184 | 0.7184 | 0.7184 | win |
| stackoverflow | 1 | 22 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 23 | 126 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 24 | 250 | 0.0 | 0.2641 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 1 | 25 | 90 | 0.0 | 0.3045 | 0.3296 | 0.4982 | 0.4982 | win |
| stackoverflow | 1 | 26 | 153 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 27 | 105 | 0.6053 | 0.6509 | 0.6509 | 0.525 | -0.08029999999999993 | loss |
| stackoverflow | 1 | 28 | 58 | 0.0 | 0.7654 | 0.7654 | 0.7654 | 0.7654 | win |
| stackoverflow | 1 | 29 | 545 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 30 | 162 | 0.2201 | 0.2201 | 0.2201 | 0.2201 | 0.0 | tie |
| stackoverflow | 1 | 31 | 27 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| stackoverflow | 1 | 32 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 33 | 226 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 34 | 240 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| stackoverflow | 1 | 35 | 276 | 0.0 | 0.0694 | 0.0694 | 0.0636 | 0.0636 | win |
| stackoverflow | 1 | 36 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 37 | 326 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 1 | 38 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 39 | 237 | 0.0 | 0.301 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 40 | 268 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 41 | 113 | 0.4959 | 0.2999 | 0.2906 | 0.1952 | -0.30069999999999997 | loss |
| stackoverflow | 1 | 42 | 166 | 0.1413 | 0.4441 | 0.1357 | 0.1357 | -0.005600000000000022 | loss |
| stackoverflow | 1 | 43 | 293 | 0.0 | 0.3008 | 0.5531 | 0.5531 | 0.5531 | win |
| stackoverflow | 1 | 44 | 37 | 0.0 | 0.1672 | 0.1564 | 0.1564 | 0.1564 | win |
| stackoverflow | 1 | 45 | 71 | 0.3869 | 0.2044 | 0.0 | 0.0 | -0.3869 | loss |
| stackoverflow | 1 | 46 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 47 | 99 | 0.3869 | 0.6131 | 0.6131 | 0.6131 | 0.22619999999999996 | win |
| stackoverflow | 1 | 48 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 49 | 59 | 0.11 | 0.7722 | 0.6809 | 0.7126 | 0.6026 | win |
| stackoverflow | 1 | 50 | 392 | 1.0 | 1.0 | 0.6309 | 0.6309 | -0.3691 | loss |
| stackoverflow | 1 | 51 | 114 | 0.0 | 0.3392 | 0.3392 | 0.1696 | 0.1696 | win |
| stackoverflow | 1 | 52 | 220 | 0.82 | 0.9758 | 0.9758 | 0.9758 | 0.15580000000000005 | win |
| stackoverflow | 1 | 53 | 67 | 0.906 | 0.9325 | 0.8603 | 0.8855 | -0.020500000000000074 | loss |
| stackoverflow | 1 | 54 | 73 | 0.0 | 0.1909 | 0.2388 | 0.1513 | 0.1513 | win |
| stackoverflow | 1 | 55 | 107 | 0.0 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | win |
| stackoverflow | 1 | 56 | 260 | 0.3221 | 0.7227 | 0.7227 | 0.7227 | 0.4006 | win |
| stackoverflow | 1 | 57 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 58 | 130 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 59 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 60 | 147 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 61 | 271 | 0.1772 | 0.1934 | 0.2184 | 0.2184 | 0.041200000000000014 | win |
| stackoverflow | 1 | 62 | 261 | 0.0 | 0.5013 | 0.5013 | 0.6241 | 0.6241 | win |
| stackoverflow | 1 | 63 | 236 | 0.0 | 0.301 | 0.3869 | 0.3869 | 0.3869 | win |
| stackoverflow | 1 | 64 | 197 | 0.0 | 0.0 | 0.1357 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 65 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 66 | 137 | 0.3155 | 0.3562 | 0.4307 | 0.5 | 0.1845 | win |
| stackoverflow | 1 | 67 | 1195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 68 | 122 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 69 | 278 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 70 | 234 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 71 | 102 | 0.0 | 0.5014 | 0.508 | 0.5748 | 0.5748 | win |
| stackoverflow | 1 | 72 | 56 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 1 | 73 | 109 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 74 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 75 | 127 | 0.3869 | 0.0 | 0.2372 | 0.6131 | 0.22619999999999996 | win |
| stackoverflow | 1 | 76 | 95 | 0.0 | 0.1815 | 0.1815 | 0.2346 | 0.2346 | win |
| stackoverflow | 1 | 77 | 113 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 1 | 78 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 79 | 173 | 0.0 | 0.5364 | 0.7537 | 0.7095 | 0.7095 | win |
| stackoverflow | 1 | 80 | 66 | 0.3066 | 0.5714 | 0.7977 | 0.7904 | 0.4838 | win |
| stackoverflow | 1 | 81 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 82 | 40 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 1 | 83 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 84 | 117 | 0.3937 | 0.8922 | 0.8922 | 0.8922 | 0.4985 | win |
| stackoverflow | 1 | 85 | 137 | 0.5594 | 0.9084 | 0.9084 | 0.9084 | 0.349 | win |
| stackoverflow | 1 | 86 | 71 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 87 | 97 | 0.1391 | 0.1128 | 0.0 | 0.1128 | -0.026300000000000004 | loss |
| stackoverflow | 1 | 88 | 81 | 0.3633 | 0.928 | 0.6886 | 0.6319 | 0.2686 | win |
| stackoverflow | 1 | 89 | 124 | 0.0 | 0.1846 | 0.1846 | 0.1934 | 0.1934 | win |
| stackoverflow | 1 | 90 | 159 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 91 | 77 | 0.0 | 0.5 | 0.5 | 0.3869 | 0.3869 | win |
| stackoverflow | 1 | 92 | 203 | 0.0 | 0.2333 | 0.2382 | 0.2382 | 0.2382 | win |
| stackoverflow | 1 | 93 | 207 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 94 | 237 | 0.0 | 0.0 | 0.1815 | 0.2021 | 0.2021 | win |
| stackoverflow | 1 | 95 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 96 | 344 | 0.0 | 0.1672 | 0.2346 | 0.148 | 0.148 | win |
| stackoverflow | 1 | 97 | 204 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 98 | 191 | 0.1617 | 0.1883 | 0.2764 | 0.3882 | 0.22649999999999998 | win |
| stackoverflow | 1 | 99 | 144 | 0.9197 | 0.525 | 0.0 | 0.0 | -0.9197 | loss |
| stackoverflow | 1 | 100 | 229 | 0.2641 | 0.2641 | 0.2641 | 0.2044 | -0.0597 | loss |
| stackoverflow | 1 | 101 | 108 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 102 | 113 | 0.0 | 0.3066 | 0.3869 | 0.2641 | 0.2641 | win |
| stackoverflow | 1 | 103 | 206 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | 0.0 | tie |
| stackoverflow | 1 | 104 | 99 | 0.1772 | 0.2372 | 0.3869 | 0.3869 | 0.20970000000000003 | win |
| stackoverflow | 1 | 105 | 113 | 1.0 | 1.0 | 0.9896 | 0.9818 | -0.018199999999999994 | loss |
| stackoverflow | 1 | 106 | 63 | 0.2184 | 0.3869 | 0.7904 | 0.7977 | 0.5792999999999999 | win |
| stackoverflow | 1 | 107 | 198 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 1 | 108 | 151 | 0.6762 | 0.7078 | 0.7078 | 0.8016 | 0.12539999999999996 | win |
| stackoverflow | 1 | 109 | 250 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 110 | 133 | 0.0 | 0.2891 | 0.2891 | 0.301 | 0.301 | win |
| stackoverflow | 1 | 111 | 402 | 0.1331 | 0.1514 | 0.1635 | 0.2048 | 0.07170000000000001 | win |
| stackoverflow | 1 | 112 | 187 | 0.2032 | 0.6621 | 0.8007 | 0.791 | 0.5878000000000001 | win |
| stackoverflow | 1 | 113 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 114 | 80 | 0.338 | 0.6508 | 0.7039 | 0.7039 | 0.36589999999999995 | win |
| stackoverflow | 1 | 115 | 312 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 1 | 116 | 223 | 0.0 | 0.2021 | 0.2961 | 0.2961 | 0.2961 | win |
| stackoverflow | 2 | 0 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 1 | 125 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 2 | 75 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 3 | 87 | 0.3869 | 0.6509 | 0.6509 | 0.6509 | 0.264 | win |
| stackoverflow | 2 | 4 | 266 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 5 | 64 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 6 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 7 | 168 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 8 | 173 | 0.3267 | 0.6019 | 0.7924 | 0.8799 | 0.5532 | win |
| stackoverflow | 2 | 9 | 305 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 10 | 252 | 0.0 | 0.0827 | 0.0827 | 0.0827 | 0.0827 | win |
| stackoverflow | 2 | 11 | 166 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 12 | 46 | 0.3715 | 0.5523 | 0.5549 | 0.5549 | 0.18339999999999995 | win |
| stackoverflow | 2 | 13 | 222 | 0.0 | 0.2021 | 0.1672 | 0.1672 | 0.1672 | win |
| stackoverflow | 2 | 14 | 190 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 15 | 244 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 16 | 125 | 0.0 | 0.6131 | 0.6131 | 0.2641 | 0.2641 | win |
| stackoverflow | 2 | 17 | 182 | 0.0 | 0.1681 | 0.1391 | 0.1391 | 0.1391 | win |
| stackoverflow | 2 | 18 | 156 | 0.0837 | 0.272 | 0.3203 | 0.326 | 0.24230000000000002 | win |
| stackoverflow | 2 | 19 | 233 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 20 | 59 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 21 | 356 | 0.0 | 0.4935 | 0.5944 | 0.6106 | 0.6106 | win |
| stackoverflow | 2 | 22 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 23 | 126 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 24 | 250 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 2 | 25 | 90 | 0.0 | 0.3296 | 0.4776 | 0.4982 | 0.4982 | win |
| stackoverflow | 2 | 26 | 153 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 27 | 105 | 0.6053 | 0.511 | 0.525 | 0.525 | -0.08029999999999993 | loss |
| stackoverflow | 2 | 28 | 58 | 0.0 | 0.7654 | 0.9469 | 0.9675 | 0.9675 | win |
| stackoverflow | 2 | 29 | 545 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 30 | 162 | 0.2201 | 0.2201 | 0.2201 | 0.2201 | 0.0 | tie |
| stackoverflow | 2 | 31 | 27 | 0.4693 | 0.4693 | 0.4693 | 0.4693 | 0.0 | tie |
| stackoverflow | 2 | 32 | 60 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 33 | 226 | 0.0 | 0.0 | 0.1692 | 0.0741 | 0.0741 | win |
| stackoverflow | 2 | 34 | 240 | 0.6309 | 1.0 | 1.0 | 1.0 | 0.3691 | win |
| stackoverflow | 2 | 35 | 276 | 0.0 | 0.0784 | 0.0734 | 0.0784 | 0.0784 | win |
| stackoverflow | 2 | 36 | 180 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 37 | 326 | 0.0 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | win |
| stackoverflow | 2 | 38 | 95 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 39 | 237 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 40 | 268 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 41 | 113 | 0.4959 | 0.4374 | 0.4374 | 0.3024 | -0.1935 | loss |
| stackoverflow | 2 | 42 | 166 | 0.1413 | 0.0 | 0.0 | 0.0 | -0.1413 | loss |
| stackoverflow | 2 | 43 | 293 | 0.0 | 0.5087 | 0.5531 | 0.6601 | 0.6601 | win |
| stackoverflow | 2 | 44 | 37 | 0.0 | 0.148 | 0.1672 | 0.1672 | 0.1672 | win |
| stackoverflow | 2 | 45 | 71 | 0.3869 | 0.0 | 0.0 | 0.0 | -0.3869 | loss |
| stackoverflow | 2 | 46 | 70 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 47 | 99 | 0.3869 | 0.6131 | 0.6131 | 0.6131 | 0.22619999999999996 | win |
| stackoverflow | 2 | 48 | 87 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 49 | 59 | 0.11 | 0.7968 | 0.9306 | 0.7968 | 0.6868 | win |
| stackoverflow | 2 | 50 | 392 | 1.0 | 0.6309 | 0.6309 | 0.6309 | -0.3691 | loss |
| stackoverflow | 2 | 51 | 114 | 0.0 | 0.1021 | 0.3392 | 0.1696 | 0.1696 | win |
| stackoverflow | 2 | 52 | 220 | 0.82 | 0.956 | 0.9709 | 0.9428 | 0.12280000000000002 | win |
| stackoverflow | 2 | 53 | 67 | 0.906 | 0.906 | 0.6979 | 0.6979 | -0.20810000000000006 | loss |
| stackoverflow | 2 | 54 | 73 | 0.0 | 0.1171 | 0.1513 | 0.1171 | 0.1171 | win |
| stackoverflow | 2 | 55 | 107 | 0.0 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | win |
| stackoverflow | 2 | 56 | 260 | 0.3221 | 0.674 | 0.7227 | 0.7227 | 0.4006 | win |
| stackoverflow | 2 | 57 | 170 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 58 | 130 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 59 | 131 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 60 | 147 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 61 | 271 | 0.1772 | 0.0 | 0.0 | 0.1846 | 0.00739999999999999 | win |
| stackoverflow | 2 | 62 | 261 | 0.0 | 0.0 | 0.0 | 0.2044 | 0.2044 | win |
| stackoverflow | 2 | 63 | 236 | 0.0 | 0.3869 | 0.4307 | 0.5 | 0.5 | win |
| stackoverflow | 2 | 64 | 197 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 65 | 162 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 66 | 137 | 0.3155 | 0.3562 | 0.4307 | 0.5 | 0.1845 | win |
| stackoverflow | 2 | 67 | 1195 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 68 | 122 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 69 | 278 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 70 | 234 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 71 | 102 | 0.0 | 0.508 | 0.5677 | 0.641 | 0.641 | win |
| stackoverflow | 2 | 72 | 56 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 2 | 73 | 109 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 74 | 85 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 75 | 127 | 0.3869 | 0.2044 | 0.6131 | 0.8066 | 0.41969999999999996 | win |
| stackoverflow | 2 | 76 | 95 | 0.0 | 0.2346 | 0.1564 | 0.1815 | 0.1815 | win |
| stackoverflow | 2 | 77 | 113 | 1.0 | 1.0 | 0.6309 | 0.6309 | -0.3691 | loss |
| stackoverflow | 2 | 78 | 136 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 79 | 173 | 0.0 | 0.6096 | 0.7366 | 0.7366 | 0.7366 | win |
| stackoverflow | 2 | 80 | 66 | 0.3066 | 0.8316 | 0.6053 | 0.4911 | 0.1845 | win |
| stackoverflow | 2 | 81 | 93 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 82 | 40 | 1.0 | 1.0 | 1.0 | 0.9197 | -0.08030000000000004 | loss |
| stackoverflow | 2 | 83 | 56 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 84 | 117 | 0.3937 | 0.8829 | 0.8922 | 0.8922 | 0.4985 | win |
| stackoverflow | 2 | 85 | 137 | 0.5594 | 0.9084 | 0.9021 | 0.9021 | 0.3427 | win |
| stackoverflow | 2 | 86 | 71 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 87 | 97 | 0.1391 | 0.2304 | 0.0 | 0.0 | -0.1391 | loss |
| stackoverflow | 2 | 88 | 81 | 0.3633 | 0.6319 | 0.6375 | 0.6319 | 0.2686 | win |
| stackoverflow | 2 | 89 | 124 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 90 | 159 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 91 | 77 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 92 | 203 | 0.0 | 0.0 | 0.1696 | 0.1696 | 0.1696 | win |
| stackoverflow | 2 | 93 | 207 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 94 | 237 | 0.0 | 0.0 | 0.1564 | 0.1815 | 0.1815 | win |
| stackoverflow | 2 | 95 | 78 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 96 | 344 | 0.0 | 0.2961 | 0.2961 | 0.2346 | 0.2346 | win |
| stackoverflow | 2 | 97 | 204 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 98 | 191 | 0.1617 | 0.1883 | 0.2624 | 0.2638 | 0.10209999999999997 | win |
| stackoverflow | 2 | 99 | 144 | 0.9197 | 0.6131 | 0.2044 | 0.0 | -0.9197 | loss |
| stackoverflow | 2 | 100 | 229 | 0.2641 | 0.2641 | 0.2641 | 0.2641 | 0.0 | tie |
| stackoverflow | 2 | 101 | 108 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 102 | 113 | 0.0 | 0.1934 | 0.2044 | 0.2372 | 0.2372 | win |
| stackoverflow | 2 | 103 | 206 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | 0.0 | tie |
| stackoverflow | 2 | 104 | 99 | 0.1772 | 0.3869 | 0.6131 | 0.3869 | 0.20970000000000003 | win |
| stackoverflow | 2 | 105 | 113 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 2 | 106 | 63 | 0.2184 | 0.2372 | 0.3066 | 0.2641 | 0.04569999999999999 | win |
| stackoverflow | 2 | 107 | 198 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| stackoverflow | 2 | 108 | 151 | 0.6762 | 0.6868 | 0.7016 | 0.7137 | 0.03749999999999998 | win |
| stackoverflow | 2 | 109 | 250 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 110 | 133 | 0.0 | 0.3333 | 0.3155 | 0.3155 | 0.3155 | win |
| stackoverflow | 2 | 111 | 402 | 0.1331 | 0.1518 | 0.2646 | 0.3062 | 0.17310000000000003 | win |
| stackoverflow | 2 | 112 | 187 | 0.2032 | 0.4381 | 0.6555 | 0.7728 | 0.5696000000000001 | win |
| stackoverflow | 2 | 113 | 205 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 114 | 80 | 0.338 | 0.7039 | 0.5307 | 0.5307 | 0.19269999999999993 | win |
| stackoverflow | 2 | 115 | 312 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| stackoverflow | 2 | 116 | 223 | 0.0 | 0.2346 | 0.2346 | 0.2346 | 0.2346 | win |
| sustainable_living | 0 | 0 | 119 | 0.1518 | 0.0694 | 0.11 | 0.0851 | -0.0667 | loss |
| sustainable_living | 0 | 1 | 262 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 2 | 241 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| sustainable_living | 0 | 3 | 65 | 0.0 | 0.6662 | 0.4852 | 0.3392 | 0.3392 | win |
| sustainable_living | 0 | 4 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 5 | 139 | 0.1846 | 0.3066 | 0.6131 | 0.6131 | 0.4285 | win |
| sustainable_living | 0 | 6 | 124 | 0.1389 | 0.4479 | 0.3843 | 0.4695 | 0.3306 | win |
| sustainable_living | 0 | 7 | 217 | 0.0 | 0.0783 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 8 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 9 | 280 | 0.0 | 0.214 | 0.3392 | 0.214 | 0.214 | win |
| sustainable_living | 0 | 10 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 11 | 350 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 12 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 13 | 126 | 0.0 | 0.1763 | 0.2344 | 0.2832 | 0.2832 | win |
| sustainable_living | 0 | 14 | 381 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 15 | 63 | 0.1389 | 0.2999 | 0.3747 | 0.3843 | 0.24539999999999998 | win |
| sustainable_living | 0 | 16 | 66 | 0.3562 | 0.3869 | 0.3869 | 0.4307 | 0.07450000000000001 | win |
| sustainable_living | 0 | 17 | 55 | 0.0 | 0.0694 | 0.0663 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 18 | 155 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 19 | 271 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 20 | 60 | 0.1301 | 0.0 | 0.0 | 0.1128 | -0.017299999999999996 | loss |
| sustainable_living | 0 | 21 | 56 | 0.0 | 0.1934 | 0.1846 | 0.1934 | 0.1934 | win |
| sustainable_living | 0 | 22 | 69 | 0.0 | 0.0636 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 23 | 124 | 0.3827 | 0.6364 | 0.6257 | 0.767 | 0.38430000000000003 | win |
| sustainable_living | 0 | 24 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 25 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 26 | 135 | 0.0843 | 0.1632 | 0.1699 | 0.1744 | 0.0901 | win |
| sustainable_living | 0 | 27 | 101 | 1.0 | 1.0 | 0.6309 | 0.5 | -0.5 | loss |
| sustainable_living | 0 | 28 | 61 | 0.0 | 0.4642 | 0.3958 | 0.4378 | 0.4378 | win |
| sustainable_living | 0 | 29 | 40 | 0.0 | 0.0 | 0.0 | 0.1131 | 0.1131 | win |
| sustainable_living | 0 | 30 | 127 | 0.5307 | 0.7654 | 0.7039 | 0.7039 | 0.17320000000000002 | win |
| sustainable_living | 0 | 31 | 83 | 0.0 | 0.2891 | 0.3869 | 0.3869 | 0.3869 | win |
| sustainable_living | 0 | 32 | 61 | 0.4693 | 0.4693 | 0.2961 | 0.2961 | -0.17320000000000002 | loss |
| sustainable_living | 0 | 33 | 79 | 0.0 | 0.3869 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 34 | 24 | 0.0 | 0.0 | 0.2184 | 0.2641 | 0.2641 | win |
| sustainable_living | 0 | 35 | 114 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 36 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 37 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 38 | 75 | 0.1171 | 0.1171 | 0.1078 | 0.0 | -0.1171 | loss |
| sustainable_living | 0 | 39 | 226 | 0.272 | 0.2666 | 0.2638 | 0.1959 | -0.07610000000000003 | loss |
| sustainable_living | 0 | 40 | 194 | 0.0 | 0.2184 | 0.2641 | 0.3869 | 0.3869 | win |
| sustainable_living | 0 | 41 | 32 | 0.0 | 0.6364 | 0.9066 | 0.9218 | 0.9218 | win |
| sustainable_living | 0 | 42 | 177 | 0.0 | 0.0 | 0.0 | 0.0875 | 0.0875 | win |
| sustainable_living | 0 | 43 | 31 | 0.1934 | 0.0 | 0.1934 | 0.1934 | 0.0 | tie |
| sustainable_living | 0 | 44 | 193 | 0.0 | 0.6309 | 0.6309 | 0.6309 | 0.6309 | win |
| sustainable_living | 0 | 45 | 175 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 0 | 46 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 47 | 84 | 0.0 | 0.5 | 1.0 | 1.0 | 1.0 | win |
| sustainable_living | 0 | 48 | 138 | 0.11 | 0.6628 | 0.8522 | 0.8166 | 0.7066 | win |
| sustainable_living | 0 | 49 | 135 | 0.0 | 0.1934 | 0.2372 | 0.2641 | 0.2641 | win |
| sustainable_living | 0 | 50 | 34 | 0.2184 | 0.1934 | 0.2044 | 0.2184 | 0.0 | tie |
| sustainable_living | 0 | 51 | 57 | 0.5 | 0.5 | 0.6309 | 0.6309 | 0.13090000000000002 | win |
| sustainable_living | 0 | 52 | 48 | 0.0 | 0.2372 | 0.2044 | 0.1846 | 0.1846 | win |
| sustainable_living | 0 | 53 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 54 | 189 | 0.3562 | 0.3869 | 0.4307 | 0.3869 | 0.030700000000000005 | win |
| sustainable_living | 0 | 55 | 50 | 0.6106 | 0.6238 | 0.6238 | 0.6106 | 0.0 | tie |
| sustainable_living | 0 | 56 | 445 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 57 | 227 | 0.2476 | 0.3191 | 0.3191 | 0.3462 | 0.09860000000000002 | win |
| sustainable_living | 0 | 58 | 125 | 0.8435 | 0.6366 | 0.7569 | 0.8062 | -0.0373 | loss |
| sustainable_living | 0 | 59 | 61 | 0.0 | 0.6309 | 0.4307 | 0.4307 | 0.4307 | win |
| sustainable_living | 0 | 60 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 61 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 62 | 143 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 63 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 64 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 65 | 70 | 0.6367 | 0.3633 | 0.3191 | 0.3191 | -0.31760000000000005 | loss |
| sustainable_living | 0 | 66 | 99 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 67 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 68 | 37 | 0.0 | 0.2201 | 0.2201 | 0.2201 | 0.2201 | win |
| sustainable_living | 0 | 69 | 66 | 0.0955 | 0.3739 | 0.4704 | 0.4907 | 0.3952 | win |
| sustainable_living | 0 | 70 | 73 | 0.5617 | 0.9715 | 0.9705 | 0.9838 | 0.42210000000000003 | win |
| sustainable_living | 0 | 71 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 72 | 84 | 0.1851 | 0.5726 | 0.6763 | 0.738 | 0.5529 | win |
| sustainable_living | 0 | 73 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 74 | 156 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 75 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 76 | 32 | 0.343 | 0.2861 | 0.3794 | 0.3794 | 0.03639999999999999 | win |
| sustainable_living | 0 | 77 | 142 | 0.0 | 0.1389 | 0.1389 | 0.1389 | 0.1389 | win |
| sustainable_living | 0 | 78 | 335 | 0.4372 | 0.7683 | 0.5531 | 0.5531 | 0.11590000000000006 | win |
| sustainable_living | 0 | 79 | 128 | 0.0 | 0.3869 | 0.6309 | 0.5 | 0.5 | win |
| sustainable_living | 0 | 80 | 84 | 0.0 | 0.4307 | 0.301 | 0.3155 | 0.3155 | win |
| sustainable_living | 0 | 81 | 81 | 0.0 | 0.2184 | 0.0 | 0.2044 | 0.2044 | win |
| sustainable_living | 0 | 82 | 100 | 0.7654 | 0.7654 | 0.7654 | 0.7039 | -0.0615 | loss |
| sustainable_living | 0 | 83 | 136 | 0.5867 | 0.2918 | 0.3933 | 0.3592 | -0.22749999999999998 | loss |
| sustainable_living | 0 | 84 | 54 | 0.7751 | 0.9877 | 0.9877 | 0.9838 | 0.2087 | win |
| sustainable_living | 0 | 85 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 86 | 114 | 0.3869 | 0.6309 | 0.6309 | 0.6309 | 0.244 | win |
| sustainable_living | 0 | 87 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 88 | 45 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| sustainable_living | 0 | 89 | 282 | 0.0 | 0.3155 | 0.2891 | 0.5 | 0.5 | win |
| sustainable_living | 0 | 90 | 110 | 0.3333 | 0.3869 | 0.3333 | 0.3869 | 0.053600000000000037 | win |
| sustainable_living | 0 | 91 | 42 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 92 | 49 | 0.0 | 0.8416 | 0.8416 | 0.858 | 0.858 | win |
| sustainable_living | 0 | 93 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 94 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 95 | 84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 0 | 96 | 93 | 0.2044 | 0.389 | 0.1934 | 0.3956 | 0.1912 | win |
| sustainable_living | 0 | 97 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 98 | 111 | 0.1672 | 0.0 | 0.0 | 0.0 | -0.1672 | loss |
| sustainable_living | 0 | 99 | 72 | 0.0 | 0.0694 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 100 | 176 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 101 | 125 | 0.281 | 0.6334 | 0.6596 | 0.6596 | 0.37859999999999994 | win |
| sustainable_living | 0 | 102 | 169 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 0 | 103 | 105 | 0.5135 | 0.7598 | 0.7877 | 0.7877 | 0.2742 | win |
| sustainable_living | 0 | 104 | 78 | 0.0 | 0.1584 | 0.1763 | 0.2122 | 0.2122 | win |
| sustainable_living | 0 | 105 | 50 | 1.0 | 0.6309 | 0.5 | 0.5 | -0.5 | loss |
| sustainable_living | 0 | 106 | 148 | 0.0 | 0.0734 | 0.0851 | 0.0851 | 0.0851 | win |
| sustainable_living | 0 | 107 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 0 | 119 | 0.1518 | 0.0784 | 0.0948 | 0.0948 | -0.056999999999999995 | loss |
| sustainable_living | 1 | 1 | 262 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 2 | 241 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| sustainable_living | 1 | 3 | 65 | 0.0 | 0.3392 | 0.4372 | 0.4372 | 0.4372 | win |
| sustainable_living | 1 | 4 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 5 | 139 | 0.1846 | 0.2641 | 0.6131 | 0.3869 | 0.20230000000000004 | win |
| sustainable_living | 1 | 6 | 124 | 0.1389 | 0.4074 | 0.5474 | 0.5638 | 0.42489999999999994 | win |
| sustainable_living | 1 | 7 | 217 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 8 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 9 | 280 | 0.0 | 0.214 | 0.1696 | 0.327 | 0.327 | win |
| sustainable_living | 1 | 10 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 11 | 350 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 12 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 13 | 126 | 0.0 | 0.2369 | 0.3188 | 0.3437 | 0.3437 | win |
| sustainable_living | 1 | 14 | 381 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 15 | 63 | 0.1389 | 0.4284 | 0.4959 | 0.3882 | 0.2493 | win |
| sustainable_living | 1 | 16 | 66 | 0.3562 | 0.4307 | 0.4307 | 0.3869 | 0.030700000000000005 | win |
| sustainable_living | 1 | 17 | 55 | 0.0 | 0.0 | 0.0663 | 0.0663 | 0.0663 | win |
| sustainable_living | 1 | 18 | 155 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 19 | 271 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 20 | 60 | 0.1301 | 0.1175 | 0.1391 | 0.151 | 0.020900000000000002 | win |
| sustainable_living | 1 | 21 | 56 | 0.0 | 0.1934 | 0.1772 | 0.2044 | 0.2044 | win |
| sustainable_living | 1 | 22 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 23 | 124 | 0.3827 | 0.7586 | 0.7586 | 0.7586 | 0.37590000000000007 | win |
| sustainable_living | 1 | 24 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 25 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 26 | 135 | 0.0843 | 0.1529 | 0.1662 | 0.2757 | 0.19140000000000001 | win |
| sustainable_living | 1 | 27 | 101 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 1 | 28 | 61 | 0.0 | 0.747 | 0.7463 | 0.7566 | 0.7566 | win |
| sustainable_living | 1 | 29 | 40 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 30 | 127 | 0.5307 | 0.7039 | 0.7654 | 0.7039 | 0.17320000000000002 | win |
| sustainable_living | 1 | 31 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 32 | 61 | 0.4693 | 0.6364 | 0.4693 | 0.4693 | 0.0 | tie |
| sustainable_living | 1 | 33 | 79 | 0.0 | 0.2891 | 0.3155 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 34 | 24 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 35 | 114 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 36 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 37 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 38 | 75 | 0.1171 | 0.0875 | 0.0875 | 0.0875 | -0.0296 | loss |
| sustainable_living | 1 | 39 | 226 | 0.272 | 0.185 | 0.1796 | 0.1796 | -0.09240000000000001 | loss |
| sustainable_living | 1 | 40 | 194 | 0.0 | 0.0 | 0.0 | 0.1846 | 0.1846 | win |
| sustainable_living | 1 | 41 | 32 | 0.0 | 0.5642 | 0.8194 | 0.818 | 0.818 | win |
| sustainable_living | 1 | 42 | 177 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 43 | 31 | 0.1934 | 0.1772 | 0.1772 | 0.0 | -0.1934 | loss |
| sustainable_living | 1 | 44 | 193 | 0.0 | 0.6309 | 0.5 | 0.5 | 0.5 | win |
| sustainable_living | 1 | 45 | 175 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 1 | 46 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 47 | 84 | 0.0 | 0.5 | 0.6309 | 1.0 | 1.0 | win |
| sustainable_living | 1 | 48 | 138 | 0.11 | 0.5175 | 0.7008 | 0.8643 | 0.7543 | win |
| sustainable_living | 1 | 49 | 135 | 0.0 | 0.2184 | 0.2372 | 0.2184 | 0.2184 | win |
| sustainable_living | 1 | 50 | 34 | 0.2184 | 0.2372 | 0.2372 | 0.2372 | 0.018799999999999983 | win |
| sustainable_living | 1 | 51 | 57 | 0.5 | 0.5 | 0.5 | 0.6309 | 0.13090000000000002 | win |
| sustainable_living | 1 | 52 | 48 | 0.0 | 0.1934 | 0.2044 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 53 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 54 | 189 | 0.3562 | 0.3869 | 0.3869 | 0.3562 | 0.0 | tie |
| sustainable_living | 1 | 55 | 50 | 0.6106 | 0.6448 | 0.6238 | 0.6238 | 0.01319999999999999 | win |
| sustainable_living | 1 | 56 | 445 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 57 | 227 | 0.2476 | 0.3462 | 0.3973 | 0.3973 | 0.1497 | win |
| sustainable_living | 1 | 58 | 125 | 0.8435 | 0.7227 | 0.7227 | 0.7227 | -0.12080000000000002 | loss |
| sustainable_living | 1 | 59 | 61 | 0.0 | 0.3869 | 0.4307 | 0.5 | 0.5 | win |
| sustainable_living | 1 | 60 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 61 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 62 | 143 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 63 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 64 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 65 | 70 | 0.6367 | 0.6367 | 0.6367 | 0.6367 | 0.0 | tie |
| sustainable_living | 1 | 66 | 99 | 0.0 | 0.098 | 0.1312 | 0.1312 | 0.1312 | win |
| sustainable_living | 1 | 67 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 68 | 37 | 0.0 | 0.2201 | 0.2201 | 0.2201 | 0.2201 | win |
| sustainable_living | 1 | 69 | 66 | 0.0955 | 0.4783 | 0.5987 | 0.5825 | 0.487 | win |
| sustainable_living | 1 | 70 | 73 | 0.5617 | 0.9582 | 0.9838 | 0.9838 | 0.42210000000000003 | win |
| sustainable_living | 1 | 71 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 72 | 84 | 0.1851 | 0.5829 | 0.6763 | 0.6763 | 0.4912 | win |
| sustainable_living | 1 | 73 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 74 | 156 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 75 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 76 | 32 | 0.343 | 0.3619 | 0.3508 | 0.343 | 0.0 | tie |
| sustainable_living | 1 | 77 | 142 | 0.0 | 0.1389 | 0.11 | 0.11 | 0.11 | win |
| sustainable_living | 1 | 78 | 335 | 0.4372 | 0.7642 | 0.6512 | 0.6512 | 0.21400000000000002 | win |
| sustainable_living | 1 | 79 | 128 | 0.0 | 0.2891 | 0.0 | 0.5 | 0.5 | win |
| sustainable_living | 1 | 80 | 84 | 0.0 | 0.3562 | 0.3155 | 0.3869 | 0.3869 | win |
| sustainable_living | 1 | 81 | 81 | 0.0 | 0.1934 | 0.2372 | 0.3869 | 0.3869 | win |
| sustainable_living | 1 | 82 | 100 | 0.7654 | 0.7654 | 0.7654 | 0.7039 | -0.0615 | loss |
| sustainable_living | 1 | 83 | 136 | 0.5867 | 0.3109 | 0.2601 | 0.2749 | -0.3118 | loss |
| sustainable_living | 1 | 84 | 54 | 0.7751 | 0.9784 | 0.9931 | 0.9931 | 0.21799999999999997 | win |
| sustainable_living | 1 | 85 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 86 | 114 | 0.3869 | 0.6309 | 0.6309 | 0.6309 | 0.244 | win |
| sustainable_living | 1 | 87 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 88 | 45 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| sustainable_living | 1 | 89 | 282 | 0.0 | 0.2891 | 0.4307 | 0.5 | 0.5 | win |
| sustainable_living | 1 | 90 | 110 | 0.3333 | 0.301 | 0.3333 | 0.3155 | -0.017799999999999983 | loss |
| sustainable_living | 1 | 91 | 42 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 92 | 49 | 0.0 | 0.6429 | 0.7975 | 0.9052 | 0.9052 | win |
| sustainable_living | 1 | 93 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 94 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 95 | 84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 1 | 96 | 93 | 0.2044 | 0.1934 | 0.1846 | 0.0 | -0.2044 | loss |
| sustainable_living | 1 | 97 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 98 | 111 | 0.1672 | 0.0 | 0.148 | 0.1672 | 0.0 | tie |
| sustainable_living | 1 | 99 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 100 | 176 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 101 | 125 | 0.281 | 0.2463 | 0.3904 | 0.5079 | 0.2269 | win |
| sustainable_living | 1 | 102 | 169 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 1 | 103 | 105 | 0.5135 | 0.7877 | 0.8048 | 0.7877 | 0.2742 | win |
| sustainable_living | 1 | 104 | 78 | 0.0 | 0.2048 | 0.2337 | 0.224 | 0.224 | win |
| sustainable_living | 1 | 105 | 50 | 1.0 | 0.3869 | 0.3562 | 0.3333 | -0.6667000000000001 | loss |
| sustainable_living | 1 | 106 | 148 | 0.0 | 0.0694 | 0.0851 | 0.2201 | 0.2201 | win |
| sustainable_living | 1 | 107 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 0 | 119 | 0.1518 | 0.0851 | 0.0851 | 0.11 | -0.04179999999999999 | loss |
| sustainable_living | 2 | 1 | 262 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 2 | 241 | 0.6131 | 0.6131 | 0.6131 | 0.6131 | 0.0 | tie |
| sustainable_living | 2 | 3 | 65 | 0.0 | 0.4522 | 0.5543 | 0.3392 | 0.3392 | win |
| sustainable_living | 2 | 4 | 65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 5 | 139 | 0.1846 | 0.3066 | 0.6131 | 0.6131 | 0.4285 | win |
| sustainable_living | 2 | 6 | 124 | 0.1389 | 0.3679 | 0.5101 | 0.5101 | 0.3712 | win |
| sustainable_living | 2 | 7 | 217 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 8 | 36 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 9 | 280 | 0.0 | 0.1696 | 0.1696 | 0.3161 | 0.3161 | win |
| sustainable_living | 2 | 10 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 11 | 350 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 12 | 49 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 13 | 126 | 0.0 | 0.2369 | 0.312 | 0.2583 | 0.2583 | win |
| sustainable_living | 2 | 14 | 381 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 15 | 63 | 0.1389 | 0.3882 | 0.3719 | 0.3647 | 0.22580000000000003 | win |
| sustainable_living | 2 | 16 | 66 | 0.3562 | 0.3562 | 0.3869 | 0.4307 | 0.07450000000000001 | win |
| sustainable_living | 2 | 17 | 55 | 0.0 | 0.0 | 0.0 | 0.0636 | 0.0636 | win |
| sustainable_living | 2 | 18 | 155 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 19 | 271 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 20 | 60 | 0.1301 | 0.1301 | 0.0 | 0.1175 | -0.0126 | loss |
| sustainable_living | 2 | 21 | 56 | 0.0 | 0.2184 | 0.1934 | 0.1934 | 0.1934 | win |
| sustainable_living | 2 | 22 | 69 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 23 | 124 | 0.3827 | 0.4693 | 0.4693 | 0.4693 | 0.08660000000000001 | win |
| sustainable_living | 2 | 24 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 25 | 98 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 26 | 135 | 0.0843 | 0.0798 | 0.1605 | 0.1641 | 0.0798 | win |
| sustainable_living | 2 | 27 | 101 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 2 | 28 | 61 | 0.0 | 0.3629 | 0.4447 | 0.4284 | 0.4284 | win |
| sustainable_living | 2 | 29 | 40 | 0.0 | 0.0 | 0.107 | 0.1312 | 0.1312 | win |
| sustainable_living | 2 | 30 | 127 | 0.5307 | 0.7654 | 0.7039 | 0.7039 | 0.17320000000000002 | win |
| sustainable_living | 2 | 31 | 83 | 0.0 | 0.0 | 0.0 | 0.2891 | 0.2891 | win |
| sustainable_living | 2 | 32 | 61 | 0.4693 | 0.6105 | 0.4693 | 0.2961 | -0.17320000000000002 | loss |
| sustainable_living | 2 | 33 | 79 | 0.0 | 0.3333 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 34 | 24 | 0.0 | 0.0 | 0.0 | 0.2641 | 0.2641 | win |
| sustainable_living | 2 | 35 | 114 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 36 | 83 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 37 | 35 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 38 | 75 | 0.1171 | 0.1009 | 0.0911 | 0.0911 | -0.025999999999999995 | loss |
| sustainable_living | 2 | 39 | 226 | 0.272 | 0.2475 | 0.1796 | 0.2266 | -0.045400000000000024 | loss |
| sustainable_living | 2 | 40 | 194 | 0.0 | 0.0 | 0.0 | 0.1772 | 0.1772 | win |
| sustainable_living | 2 | 41 | 32 | 0.0 | 0.338 | 0.5642 | 0.5833 | 0.5833 | win |
| sustainable_living | 2 | 42 | 177 | 0.0 | 0.0911 | 0.0 | 0.0875 | 0.0875 | win |
| sustainable_living | 2 | 43 | 31 | 0.1934 | 0.1772 | 0.0 | 0.0 | -0.1934 | loss |
| sustainable_living | 2 | 44 | 193 | 0.0 | 0.4307 | 1.0 | 0.6309 | 0.6309 | win |
| sustainable_living | 2 | 45 | 175 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 2 | 46 | 186 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 47 | 84 | 0.0 | 0.5 | 1.0 | 1.0 | 1.0 | win |
| sustainable_living | 2 | 48 | 138 | 0.11 | 0.3301 | 0.4284 | 0.6835 | 0.5735 | win |
| sustainable_living | 2 | 49 | 135 | 0.0 | 0.2044 | 0.2372 | 0.2372 | 0.2372 | win |
| sustainable_living | 2 | 50 | 34 | 0.2184 | 0.1934 | 0.2044 | 0.1934 | -0.025000000000000022 | loss |
| sustainable_living | 2 | 51 | 57 | 0.5 | 0.6309 | 0.6309 | 1.0 | 0.5 | win |
| sustainable_living | 2 | 52 | 48 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 53 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 54 | 189 | 0.3562 | 0.3869 | 0.5 | 0.4307 | 0.07450000000000001 | win |
| sustainable_living | 2 | 55 | 50 | 0.6106 | 0.6238 | 0.6238 | 0.6106 | 0.0 | tie |
| sustainable_living | 2 | 56 | 445 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 57 | 227 | 0.2476 | 0.3764 | 0.3854 | 0.3973 | 0.1497 | win |
| sustainable_living | 2 | 58 | 125 | 0.8435 | 0.6992 | 0.6844 | 0.7227 | -0.12080000000000002 | loss |
| sustainable_living | 2 | 59 | 61 | 0.0 | 0.0 | 0.3155 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 60 | 51 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 61 | 50 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 62 | 143 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 63 | 104 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 64 | 97 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 65 | 70 | 0.6367 | 0.6984 | 0.5856 | 0.5856 | -0.051100000000000034 | loss |
| sustainable_living | 2 | 66 | 99 | 0.0 | 0.214 | 0.3348 | 0.3452 | 0.3452 | win |
| sustainable_living | 2 | 67 | 53 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 68 | 37 | 0.0 | 0.1389 | 0.2201 | 0.2201 | 0.2201 | win |
| sustainable_living | 2 | 69 | 66 | 0.0955 | 0.3829 | 0.4783 | 0.4907 | 0.3952 | win |
| sustainable_living | 2 | 70 | 73 | 0.5617 | 0.9582 | 0.9651 | 1.0 | 0.4383 | win |
| sustainable_living | 2 | 71 | 34 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 72 | 84 | 0.1851 | 0.5829 | 0.6763 | 0.727 | 0.5419 | win |
| sustainable_living | 2 | 73 | 123 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 74 | 156 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 75 | 107 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 76 | 32 | 0.343 | 0.2861 | 0.3794 | 0.3619 | 0.018899999999999972 | win |
| sustainable_living | 2 | 77 | 142 | 0.0 | 0.11 | 0.1389 | 0.1389 | 0.1389 | win |
| sustainable_living | 2 | 78 | 335 | 0.4372 | 0.3981 | 0.3836 | 0.6068 | 0.16960000000000003 | win |
| sustainable_living | 2 | 79 | 128 | 0.0 | 1.0 | 1.0 | 0.6309 | 0.6309 | win |
| sustainable_living | 2 | 80 | 84 | 0.0 | 0.3869 | 0.3869 | 0.3869 | 0.3869 | win |
| sustainable_living | 2 | 81 | 81 | 0.0 | 0.2184 | 0.2184 | 0.2641 | 0.2641 | win |
| sustainable_living | 2 | 82 | 100 | 0.7654 | 0.7039 | 0.6714 | 0.6714 | -0.09399999999999997 | loss |
| sustainable_living | 2 | 83 | 136 | 0.5867 | 0.4088 | 0.3834 | 0.3785 | -0.2082 | loss |
| sustainable_living | 2 | 84 | 54 | 0.7751 | 0.9877 | 0.9784 | 0.9705 | 0.19540000000000002 | win |
| sustainable_living | 2 | 85 | 120 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 86 | 114 | 0.3869 | 0.6309 | 0.6309 | 0.6309 | 0.244 | win |
| sustainable_living | 2 | 87 | 90 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 88 | 45 | 0.5 | 1.0 | 1.0 | 1.0 | 0.5 | win |
| sustainable_living | 2 | 89 | 282 | 0.0 | 0.3333 | 0.3155 | 0.3333 | 0.3333 | win |
| sustainable_living | 2 | 90 | 110 | 0.3333 | 0.0 | 0.3562 | 0.3562 | 0.02290000000000003 | win |
| sustainable_living | 2 | 91 | 42 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 92 | 49 | 0.0 | 0.8512 | 0.8512 | 0.8512 | 0.8512 | win |
| sustainable_living | 2 | 93 | 106 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 94 | 92 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 95 | 84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 | tie |
| sustainable_living | 2 | 96 | 93 | 0.2044 | 0.2184 | 0.2044 | 0.2184 | 0.014000000000000012 | win |
| sustainable_living | 2 | 97 | 118 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 98 | 111 | 0.1672 | 0.0 | 0.0 | 0.0 | -0.1672 | loss |
| sustainable_living | 2 | 99 | 72 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 100 | 176 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 101 | 125 | 0.281 | 0.631 | 0.6526 | 0.6646 | 0.38359999999999994 | win |
| sustainable_living | 2 | 102 | 169 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |
| sustainable_living | 2 | 103 | 105 | 0.5135 | 0.7757 | 0.7757 | 0.7757 | 0.2622 | win |
| sustainable_living | 2 | 104 | 78 | 0.0 | 0.3052 | 0.2122 | 0.2051 | 0.2051 | win |
| sustainable_living | 2 | 105 | 50 | 1.0 | 0.5 | 0.5 | 0.5 | -0.5 | loss |
| sustainable_living | 2 | 106 | 148 | 0.0 | 0.11 | 0.1389 | 0.2863 | 0.2863 | win |
| sustainable_living | 2 | 107 | 96 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | tie |

</details>

The 103 result rows match the biology seed-0 subset above exactly. [Historical biology CSV](https://github.com/damidirad/Think_QE_IR2/blob/6d47a56/analysis/query_difficulty/results/query_difficulty.csv) · [Historical figures](https://github.com/damidirad/Think_QE_IR2/tree/6d47a56/analysis/query_difficulty/results/figures)

### TREC DL19 document dynamics

Qwen3.8-27B, 43 judged queries, three seeds. The four rounds include BM25 and give 516 query-seed top-five lists. Gold means relevance grade ≥ 2. Cumulative recall takes the union of rankings through a round.

| Depth | R0 | R1 | R2 | R3 |
|---|---|---|---|---|
| 5 | 0.1137 | 0.1844 | 0.2017 | 0.2080 |
| 10 | 0.1751 | 0.2734 | 0.2870 | 0.2916 |
| 100 | 0.4910 | 0.6356 | 0.6499 | 0.6523 |
| 1000 | 0.7501 | 0.8881 | 0.8984 | 0.9023 |

The following passage-filter figures are means per query-seed. The rejection rate is the mean of per-query-seed ratios.

| | R1 | R2 | R3 |
|---|---|---|---|
| Inspected | 5.00 | 7.71 | 10.40 |
| Rejected | 0.00 | 2.71 | 5.40 |
| Accepted | 5.00 | 5.00 | 5.00 |
| Rejection rate (%) | 0.00 | 31.64 | 51.63 |
| Blacklist size | 0.00 | 2.71 | 5.47 |
| Generations affected (%) | 0.00 | 87.60 | 100.00 |

### Five DL19 case studies

These seed-0 cases illustrate different trajectories. Rel@5 counts the passages in the first five ranks judged grade ≥ 2.

| Query | Text | BM25 | R1 | R2 | R3 | Δ (R3 − BM25) | Rel@5 (BM25→R1→R2→R3) | Pattern |
|---|---|---|---|---|---|---|---|---|
| 19335 | anthropological definition of environment | 0.605 | 0.747 | 0.817 | 0.838 | +0.233 | 2→4→5→5 | gradual improvement |
| 962179 | when was the salvation army founded | 0.066 | 1.000 | 1.000 | 0.940 | +0.874 | 0→5→5→5 | strong R1 gain |
| 489204 | right pelvic pain causes | 0.314 | 0.136 | 0.138 | 0.135 | −0.179 | 2→0→0→0 | decline |
| 182539 | example of monotonic function | 0.509 | 0.615 | 0.611 | 0.615 | +0.106 | 1→2→2→3 | moderate improvement |
| 183378 | exons definition biology | 0.377 | 1.000 | 0.943 | 0.943 | +0.566 | 2→5→5→5 | strong R1 gain |

### DL19 semantic similarity, reachability and filtering from scratch

Cosine similarity uses the precomputed SBERT passage embeddings. These are aggregate CSVs from the retrieval-dynamics scripts. The per-query and per-seed sources remain linked below.

**Semantic similarity across all DL19 queries and seeds**

| round | within_similarity | cross_similarity | cross_distinct_ids | gold_similarity | overlap | semantic_novelty | new_documents | gold_hits | precision_at_5 | gold_recall_at_5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.564836 | — | — | 0.476173 | — | — | 5.000000 | 2.395349 | 0.479070 | 0.113655 |
| 1 | 0.638871 | 0.591322 | 0.553027 | 0.530976 | 0.440310 | 0.329743 | 2.798450 | 3.077519 | 0.615504 | 0.152810 |
| 2 | 0.648779 | 0.699356 | 0.638819 | 0.539647 | 0.857364 | 0.268500 | 0.604651 | 3.193798 | 0.638760 | 0.163937 |
| 3 | 0.649726 | 0.709114 | 0.644903 | 0.538901 | 0.905426 | 0.215339 | 0.379845 | 3.186047 | 0.637209 | 0.161756 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/semantic_similarity_summary.csv)

**Semantic similarity standard deviations**

| round | within_similarity | cross_similarity | cross_distinct_ids | gold_similarity | overlap | semantic_novelty | new_documents | gold_hits | precision_at_5 | gold_recall_at_5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.165994 | — | — | 0.144258 | — | — | 0.000000 | 1.575701 | 0.315140 | 0.172225 |
| 1 | 0.161015 | 0.147119 | 0.157953 | 0.141595 | 0.256199 | 0.170089 | 1.280996 | 1.640811 | 0.328162 | 0.199224 |
| 2 | 0.158958 | 0.137005 | 0.161326 | 0.136277 | 0.114163 | 0.178378 | 0.515659 | 1.594024 | 0.318805 | 0.204828 |
| 3 | 0.154346 | 0.128165 | 0.156823 | 0.136573 | 0.086352 | 0.127687 | 0.388876 | 1.647994 | 0.329599 | 0.202769 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/semantic_similarity_std.csv)

**DL19 and DL20 cosine similarity calibration**

| dataset | category | pairs | mean | std | p25 | median | p75 | p90 | p95 | p99 | above_0.7_pct | above_0.8_pct | above_0.9_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dl19 | Relevant-Relevant | 157414 | 0.504765 | 0.174592 | 0.379847 | 0.503581 | 0.627010 | 0.734838 | 0.793418 | 0.915947 | 14.013366 | 4.601243 | 1.208914 |
| dl19 | Relevant-Related | 137502 | 0.433947 | 0.158371 | 0.322555 | 0.434451 | 0.541797 | 0.640541 | 0.696732 | 0.798510 | 4.773021 | 0.974531 | 0.175270 |
| dl19 | Relevant-Nonrelevant | 371553 | 0.340665 | 0.179440 | 0.218498 | 0.347345 | 0.463600 | 0.566287 | 0.630310 | 0.749806 | 2.106294 | 0.411785 | 0.043062 |
| dl20 | Relevant-Relevant | 50911 | 0.535384 | 0.182538 | 0.410509 | 0.534228 | 0.666738 | 0.770502 | 0.830906 | 0.948894 | 19.701047 | 7.214551 | 2.256880 |
| dl20 | Relevant-Related | 83273 | 0.458373 | 0.178552 | 0.330151 | 0.465460 | 0.585849 | 0.688705 | 0.743988 | 0.844039 | 8.783159 | 2.063094 | 0.404693 |
| dl20 | Relevant-Nonrelevant | 238713 | 0.342207 | 0.195059 | 0.196116 | 0.344607 | 0.483886 | 0.595535 | 0.662606 | 0.772824 | 3.185415 | 0.570141 | 0.079175 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/similarity_calibration.csv)

**Gold reachability for each round and cutoff**

| cutoff | round | total_gold | current_gold | new_gold | retained_gold | lost_gold | recovered_gold | cumulative_gold | remaining_unseen_gold | recall | cumulative_recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 58.162791 | 2.395349 | 2.395349 | 0.000000 | 0.000000 | 0.000000 | 2.395349 | 55.767442 | 0.113655 | 0.113655 |
| 5 | 1 | 58.162791 | 3.077519 | 1.759690 | 1.317829 | 1.077519 | 0.000000 | 4.155039 | 54.007752 | 0.152810 | 0.184403 |
| 5 | 2 | 58.162791 | 3.193798 | 0.372093 | 2.767442 | 0.310078 | 0.054264 | 4.527132 | 53.635659 | 0.163937 | 0.201704 |
| 5 | 3 | 58.162791 | 3.186047 | 0.248062 | 2.875969 | 0.317829 | 0.062016 | 4.775194 | 53.387597 | 0.161756 | 0.207991 |
| 10 | 0 | 58.162791 | 4.116279 | 4.116279 | 0.000000 | 0.000000 | 0.000000 | 4.116279 | 54.046512 | 0.175128 | 0.175128 |
| 10 | 1 | 58.162791 | 5.627907 | 2.736434 | 2.891473 | 1.224806 | 0.000000 | 6.852713 | 51.310078 | 0.241951 | 0.273407 |
| 10 | 2 | 58.162791 | 5.635659 | 0.403101 | 5.155039 | 0.472868 | 0.077519 | 7.255814 | 50.906977 | 0.246215 | 0.287040 |
| 10 | 3 | 58.162791 | 5.666667 | 0.116279 | 5.403101 | 0.232558 | 0.147287 | 7.372093 | 50.790698 | 0.247214 | 0.291555 |
| 100 | 0 | 58.162791 | 19.674419 | 19.674419 | 0.000000 | 0.000000 | 0.000000 | 19.674419 | 38.488372 | 0.491050 | 0.491050 |
| 100 | 1 | 58.162791 | 26.379845 | 8.883721 | 17.496124 | 2.178295 | 0.000000 | 28.558140 | 29.604651 | 0.609855 | 0.635649 |
| 100 | 2 | 58.162791 | 26.612403 | 0.759690 | 25.426357 | 0.953488 | 0.426357 | 29.317829 | 28.844961 | 0.615771 | 0.649946 |
| 100 | 3 | 58.162791 | 26.852713 | 0.232558 | 26.162791 | 0.449612 | 0.457364 | 29.550388 | 28.612403 | 0.616607 | 0.652330 |
| 1000 | 0 | 58.162791 | 40.674419 | 40.674419 | 0.000000 | 0.000000 | 0.000000 | 40.674419 | 17.488372 | 0.750145 | 0.750145 |
| 1000 | 1 | 58.162791 | 48.899225 | 9.155039 | 39.744186 | 0.930233 | 0.000000 | 49.829457 | 8.333333 | 0.875740 | 0.888077 |
| 1000 | 2 | 58.162791 | 48.844961 | 0.418605 | 48.155039 | 0.744186 | 0.271318 | 50.248062 | 7.914729 | 0.879773 | 0.898385 |
| 1000 | 3 | 58.162791 | 48.868217 | 0.093023 | 48.612403 | 0.232558 | 0.162791 | 50.341085 | 7.821705 | 0.883583 | 0.902267 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_gold_reachability/gold_reachability_summary.csv)

**Passage-filter means**

| round | available_candidates | inspected_candidates | accepted_passages | blacklist_rejections | new_blacklist_additions | total_rejected | rejection_rate | blacklist_size | unique_accepted_passages | replacement_candidates | incomplete_context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1000.000000 | 5.000000 | 5.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 5.000000 | 0.000000 | 0.000000 |
| 2 | 1000.000000 | 7.705426 | 5.000000 | 0.000000 | 2.705426 | 2.705426 | 0.316399 | 2.705426 | 5.000000 | 2.705426 | 0.000000 |
| 3 | 1000.000000 | 10.395349 | 5.000000 | 2.635659 | 2.759690 | 5.395349 | 0.516312 | 5.465116 | 5.000000 | 5.395349 | 0.000000 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_document_redundancy/redundancy_summary.csv)

**Passage-filter totals and pooled rejection rates**

| round | inspected_candidates | accepted_passages | blacklist_rejections | new_blacklist_additions | total_rejected | incomplete_context | pooled_rejection_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 645 | 645 | 0 | 0 | 0 | 0 | 0.000000 |
| 2 | 994 | 645 | 0 | 349 | 349 | 0 | 0.351107 |
| 3 | 1341 | 645 | 340 | 356 | 696 | 0 | 0.519016 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_document_redundancy/redundancy_totals.csv)

**Per-round scores for the five selected case studies**

| query_id | round | relevant_at_5 | ndcg_at_5 | ndcg_at_10 | top5_overlap | new_relevant_at_5 |
| --- | --- | --- | --- | --- | --- | --- |
| 182539 | 0 | 1 | 0.385233 | 0.509062 | — | — |
| 182539 | 1 | 2 | 0.452288 | 0.614918 | 3.000000 | 2.000000 |
| 182539 | 2 | 2 | 0.463082 | 0.611396 | 4.000000 | 0.000000 |
| 182539 | 3 | 3 | 0.523314 | 0.614990 | 4.000000 | 1.000000 |
| 183378 | 0 | 2 | 0.380520 | 0.376807 | — | — |
| 183378 | 1 | 5 | 1.000000 | 1.000000 | 0.000000 | 5.000000 |
| 183378 | 2 | 5 | 1.000000 | 0.943211 | 5.000000 | 0.000000 |
| 183378 | 3 | 5 | 1.000000 | 0.943211 | 4.000000 | 1.000000 |
| 19335 | 0 | 2 | 0.597980 | 0.605109 | — | — |
| 19335 | 1 | 4 | 0.686198 | 0.747200 | 2.000000 | 3.000000 |
| 19335 | 2 | 5 | 0.766780 | 0.817344 | 4.000000 | 1.000000 |
| 19335 | 3 | 5 | 0.781304 | 0.837599 | 5.000000 | 0.000000 |
| 489204 | 0 | 2 | 0.380899 | 0.314115 | — | — |
| 489204 | 1 | 0 | 0.116774 | 0.136302 | 0.000000 | 0.000000 |
| 489204 | 2 | 0 | 0.111377 | 0.137866 | 5.000000 | 0.000000 |
| 489204 | 3 | 0 | 0.107965 | 0.135381 | 5.000000 | 0.000000 |
| 962179 | 0 | 0 | 0.000000 | 0.066254 | — | — |
| 962179 | 1 | 5 | 1.000000 | 1.000000 | 0.000000 | 5.000000 |
| 962179 | 2 | 5 | 1.000000 | 1.000000 | 5.000000 | 0.000000 |
| 962179 | 3 | 5 | 1.000000 | 0.940488 | 5.000000 | 0.000000 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_five_query_case_studies/selected_query_metrics.csv)

**DL19 query 19335 similarity pilot**

| query_id | round | within_similarity | cross_similarity | cross_distinct_ids | semantic_novelty | gold_similarity | previous_round_overlap | new_documents | gold_documents_retrieved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 19335 | 0 | 0.510217 | — | — | — | 0.604221 | — | 5 | 2 |
| 19335 | 1 | 0.667658 | 0.626772 | 0.594318 | 0.142997 | 0.672937 | 0.400000 | 3 | 4 |
| 19335 | 2 | 0.654166 | 0.716326 | 0.662293 | — | 0.670646 | 0.800000 | 0 | 5 |
| 19335 | 3 | 0.654166 | 0.723333 | 0.654167 | — | 0.670646 | 1.000000 | 0 | 5 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_19335/pilot_similarity_results.csv)

**DL19 query 19335 pilot by seed**

| query_id | seed | round | within_similarity | cross_similarity | cross_distinct_ids | semantic_novelty | gold_similarity | overlap | new_documents | gold_hits | precision_at_5 | gold_recall_at_5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 19335 | 0 | 0 | 0.510217 | — | — | — | 0.604221 | — | 5 | 2 | 0.400000 | 0.285714 |
| 19335 | 0 | 1 | 0.667658 | 0.626772 | 0.594318 | 0.142997 | 0.672937 | 0.400000 | 3 | 4 | 0.800000 | 0.571429 |
| 19335 | 0 | 2 | 0.654166 | 0.716326 | 0.662293 | — | 0.670646 | 0.800000 | 0 | 5 | 1.000000 | 0.714286 |
| 19335 | 0 | 3 | 0.654166 | 0.723333 | 0.654167 | — | 0.670646 | 1.000000 | 0 | 5 | 1.000000 | 0.714286 |
| 19335 | 1 | 0 | 0.510217 | — | — | — | 0.604221 | — | 5 | 2 | 0.400000 | 0.285714 |
| 19335 | 1 | 1 | 0.667658 | 0.626773 | 0.594318 | 0.142997 | 0.672937 | 0.400000 | 3 | 4 | 0.800000 | 0.571429 |
| 19335 | 1 | 2 | 0.667658 | 0.734126 | 0.667658 | — | 0.672937 | 1.000000 | 0 | 4 | 0.800000 | 0.571429 |
| 19335 | 1 | 3 | 0.667658 | 0.734126 | 0.667658 | — | 0.672937 | 1.000000 | 0 | 4 | 0.800000 | 0.571429 |
| 19335 | 2 | 0 | 0.510217 | — | — | — | 0.604221 | — | 5 | 2 | 0.400000 | 0.285714 |
| 19335 | 2 | 1 | 0.718417 | 0.633174 | 0.601277 | 0.195016 | 0.697664 | 0.400000 | 3 | 5 | 1.000000 | 0.714286 |
| 19335 | 2 | 2 | 0.718417 | 0.774733 | 0.718417 | — | 0.697664 | 1.000000 | 0 | 5 | 1.000000 | 0.714286 |
| 19335 | 2 | 3 | 0.667658 | 0.711463 | 0.672117 | 0.040195 | 0.672937 | 0.600000 | 1 | 4 | 0.800000 | 0.571429 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_all_seeds/all_seeds_similarity.csv)

**DL19 query 19335 pilot means and standard deviations**

| round | within_similarity | cross_distinct_ids | semantic_novelty | gold_similarity | overlap | gold_hits | precision_at_5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.510217 | — | — | 0.604221 | — | 2.000000 | 0.400000 |
| 1 | 0.684577 | 0.596637 | 0.160337 | 0.681179 | 0.400000 | 4.333333 | 0.866667 |
| 2 | 0.680080 | 0.682789 | — | 0.680416 | 0.933333 | 4.666667 | 0.933333 |
| 3 | 0.663161 | 0.664647 | 0.040195 | 0.672173 | 0.866667 | 4.333333 | 0.866667 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_all_seeds/seed_averaged_similarity.csv)

<details>
<summary>Cosine similarity calibration by topic (97 topics)</summary>

| dataset | query_id | n_relevant | n_related | n_nonrelevant | rel_rel | rel_related | rel_nonrel |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dl19 | 1037798 | 7 | 6 | 141 | 0.501464 | 0.452713 | 0.194121 |
| dl19 | 104861 | 111 | 30 | 165 | 0.584651 | 0.509051 | 0.377342 |
| dl19 | 1063750 | 183 | 93 | 116 | 0.492700 | 0.449387 | 0.341059 |
| dl19 | 1103812 | 11 | 20 | 110 | 0.471327 | 0.438539 | 0.261237 |
| dl19 | 1106007 | 41 | 19 | 118 | 0.436210 | 0.236030 | 0.232095 |
| dl19 | 1110199 | 28 | 7 | 140 | 0.435032 | 0.380968 | 0.331459 |
| dl19 | 1112341 | 119 | 23 | 81 | 0.397336 | 0.309496 | 0.225612 |
| dl19 | 1113437 | 25 | 52 | 103 | 0.540987 | 0.487329 | 0.338429 |
| dl19 | 1114646 | 12 | 40 | 99 | 0.674886 | 0.468451 | 0.332113 |
| dl19 | 1114819 | 213 | 128 | 129 | 0.434197 | 0.386282 | 0.259718 |
| dl19 | 1115776 | 4 | 20 | 128 | 0.623150 | 0.502710 | 0.333481 |
| dl19 | 1117099 | 83 | 36 | 138 | 0.600601 | 0.523227 | 0.427849 |
| dl19 | 1121402 | 23 | 23 | 100 | 0.596746 | 0.558924 | 0.331532 |
| dl19 | 1121709 | 3 | 9 | 166 | 0.495444 | 0.332745 | 0.140368 |
| dl19 | 1124210 | 120 | 19 | 191 | 0.557080 | 0.373617 | 0.479833 |
| dl19 | 1129237 | 17 | 11 | 119 | 0.597503 | 0.447536 | 0.381690 |
| dl19 | 1133167 | 219 | 66 | 207 | 0.507852 | 0.423599 | 0.280748 |
| dl19 | 130510 | 14 | 14 | 105 | 0.571569 | 0.463528 | 0.284190 |
| dl19 | 131843 | 19 | 45 | 68 | 0.432864 | 0.274202 | 0.177768 |
| dl19 | 146187 | 8 | 15 | 115 | 0.635057 | 0.454748 | 0.326751 |
| dl19 | 148538 | 32 | 69 | 58 | 0.548195 | 0.552277 | 0.368929 |
| dl19 | 156493 | 117 | 16 | 167 | 0.555851 | 0.495383 | 0.369867 |
| dl19 | 168216 | 200 | 89 | 293 | 0.556644 | 0.406414 | 0.388101 |
| dl19 | 182539 | 9 | 44 | 79 | 0.614241 | 0.514502 | 0.169517 |
| dl19 | 183378 | 175 | 54 | 222 | 0.488122 | 0.452020 | 0.384434 |
| dl19 | 19335 | 7 | 13 | 174 | 0.680729 | 0.508809 | 0.434752 |
| dl19 | 207786 | 11 | 13 | 113 | 0.445375 | 0.414819 | 0.267993 |
| dl19 | 264014 | 152 | 59 | 171 | 0.569843 | 0.537664 | 0.337296 |
| dl19 | 359349 | 25 | 31 | 83 | 0.679605 | 0.527062 | 0.432062 |
| dl19 | 405717 | 7 | 28 | 109 | 0.712127 | 0.625501 | 0.446593 |
| dl19 | 443396 | 63 | 31 | 94 | 0.359476 | 0.279379 | 0.065593 |
| dl19 | 451602 | 100 | 54 | 66 | 0.437522 | 0.364262 | 0.246693 |
| dl19 | 47923 | 41 | 71 | 31 | 0.517126 | 0.514032 | 0.312982 |
| dl19 | 489204 | 24 | 72 | 79 | 0.713011 | 0.606054 | 0.398962 |
| dl19 | 490595 | 24 | 31 | 93 | 0.674530 | 0.573690 | 0.342587 |
| dl19 | 527433 | 34 | 41 | 85 | 0.587181 | 0.503089 | 0.319777 |
| dl19 | 573724 | 13 | 56 | 72 | 0.730173 | 0.601061 | 0.349376 |
| dl19 | 833860 | 42 | 33 | 82 | 0.553723 | 0.405676 | 0.276685 |
| dl19 | 855410 | 3 | 1 | 179 | 0.492992 | 0.474640 | 0.163300 |
| dl19 | 87181 | 31 | 52 | 75 | 0.621162 | 0.530830 | 0.427131 |
| dl19 | 87452 | 31 | 50 | 58 | 0.364480 | 0.342406 | 0.218932 |
| dl19 | 915593 | 79 | 13 | 100 | 0.423537 | 0.419415 | 0.316428 |
| dl19 | 962179 | 21 | 4 | 136 | 0.591528 | 0.598639 | 0.307300 |
| dl20 | 1030303 | 6 | 0 | 166 | 0.367934 | — | 0.141869 |
| dl20 | 1037496 | 30 | 51 | 79 | 0.496336 | 0.321479 | 0.264840 |
| dl20 | 1043135 | 30 | 14 | 140 | 0.532573 | 0.490687 | 0.359307 |
| dl20 | 1051399 | 10 | 44 | 146 | 0.446231 | 0.253181 | 0.177828 |
| dl20 | 1064670 | 4 | 17 | 178 | 0.608802 | 0.482376 | 0.306544 |
| dl20 | 1071750 | 8 | 28 | 120 | 0.519788 | 0.520879 | 0.269354 |
| dl20 | 1105792 | 7 | 5 | 155 | 0.624428 | 0.475108 | 0.150754 |
| dl20 | 1106979 | 18 | 48 | 91 | 0.550300 | 0.327266 | 0.233791 |
| dl20 | 1108651 | 76 | 39 | 211 | 0.446277 | 0.430558 | 0.343952 |
| dl20 | 1109707 | 118 | 42 | 177 | 0.482031 | 0.436975 | 0.441800 |
| dl20 | 1110678 | 4 | 79 | 127 | 0.672285 | 0.321030 | 0.195200 |
| dl20 | 1113256 | 12 | 18 | 124 | 0.814155 | 0.535831 | 0.373648 |
| dl20 | 1115210 | 3 | 8 | 188 | 0.290057 | 0.284929 | 0.174921 |
| dl20 | 1116380 | 6 | 10 | 195 | 0.656520 | 0.627231 | 0.336765 |
| dl20 | 1121353 | 3 | 94 | 126 | 0.777618 | 0.465030 | 0.324224 |
| dl20 | 1122767 | 37 | 86 | 53 | 0.497524 | 0.420437 | 0.278240 |
| dl20 | 1127540 | 13 | 14 | 129 | 0.560242 | 0.312595 | 0.129266 |
| dl20 | 1131069 | 3 | 0 | 174 | 0.819232 | — | 0.323857 |
| dl20 | 1132532 | 72 | 38 | 107 | 0.638846 | 0.496052 | 0.411123 |
| dl20 | 1133579 | 17 | 60 | 119 | 0.667672 | 0.603177 | 0.384570 |
| dl20 | 1136043 | 11 | 26 | 134 | 0.463259 | 0.447218 | 0.274709 |
| dl20 | 1136047 | 6 | 15 | 143 | 0.676961 | 0.619929 | 0.517164 |
| dl20 | 1136962 | 41 | 31 | 82 | 0.526918 | 0.465183 | 0.374753 |
| dl20 | 118440 | 98 | 119 | 127 | 0.618908 | 0.535445 | 0.215068 |
| dl20 | 121171 | 69 | 148 | 124 | 0.297839 | 0.286709 | 0.165704 |
| dl20 | 135802 | 9 | 8 | 195 | 0.500151 | 0.297874 | 0.131971 |
| dl20 | 141630 | 13 | 105 | 82 | 0.645027 | 0.574889 | 0.451049 |
| dl20 | 156498 | 7 | 5 | 169 | 0.628289 | 0.541165 | 0.429261 |
| dl20 | 169208 | 12 | 12 | 142 | 0.577837 | 0.516062 | 0.368893 |
| dl20 | 174463 | 62 | 32 | 155 | 0.612514 | 0.512165 | 0.250877 |
| dl20 | 23849 | 46 | 51 | 120 | 0.441550 | 0.351194 | 0.248807 |
| dl20 | 258062 | 26 | 0 | 291 | 0.591701 | — | 0.425360 |
| dl20 | 324585 | 11 | 0 | 155 | 0.788216 | — | 0.259531 |
| dl20 | 330975 | 41 | 19 | 131 | 0.699601 | 0.681021 | 0.454128 |
| dl20 | 332593 | 27 | 26 | 126 | 0.593725 | 0.522442 | 0.474079 |
| dl20 | 336901 | 3 | 0 | 171 | 0.470639 | — | 0.233115 |
| dl20 | 390360 | 14 | 21 | 181 | 0.372044 | 0.297577 | 0.268244 |
| dl20 | 405163 | 98 | 20 | 180 | 0.452184 | 0.357867 | 0.283929 |
| dl20 | 42255 | 6 | 1 | 196 | 0.670849 | 0.653464 | 0.477850 |
| dl20 | 47210 | 29 | 45 | 85 | 0.731028 | 0.689106 | 0.479463 |
| dl20 | 555530 | 84 | 72 | 122 | 0.710787 | 0.571855 | 0.490115 |
| dl20 | 583468 | 67 | 49 | 166 | 0.685814 | 0.557855 | 0.343026 |
| dl20 | 640502 | 121 | 55 | 192 | 0.543260 | 0.555484 | 0.464820 |
| dl20 | 67316 | 23 | 34 | 172 | 0.498938 | 0.417611 | 0.340019 |
| dl20 | 673670 | 18 | 17 | 168 | 0.416223 | 0.324958 | 0.140355 |
| dl20 | 701453 | 16 | 26 | 122 | 0.761958 | 0.616908 | 0.458272 |
| dl20 | 730539 | 10 | 16 | 152 | 0.383337 | 0.377310 | 0.207278 |
| dl20 | 768208 | 7 | 36 | 120 | 0.644241 | 0.387320 | 0.149574 |
| dl20 | 877809 | 39 | 44 | 124 | 0.436932 | 0.354822 | 0.307959 |
| dl20 | 911232 | 4 | 14 | 134 | 0.589717 | 0.398110 | 0.193962 |
| dl20 | 914916 | 69 | 63 | 87 | 0.391081 | 0.378217 | 0.287857 |
| dl20 | 938400 | 48 | 54 | 104 | 0.569884 | 0.434531 | 0.277221 |
| dl20 | 940547 | 36 | 65 | 133 | 0.495759 | 0.458007 | 0.332300 |
| dl20 | 997622 | 18 | 16 | 190 | 0.617625 | 0.463133 | 0.321634 |

[Source CSV](/scratch-shared/scur0915/embedding_analysis/ground_truth_similarity.csv)

</details>

<details>
<summary>Query 19335 cross-round cosine matrices</summary>

[cross_R1_R0.csv](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_19335/cross_R1_R0.csv)

|  | 8412684 | 3175481 | 8635981 | 7267248 | 1726 |
| --- | --- | --- | --- | --- | --- |
| 8412684 | 1.000000 | 0.714078 | 0.464691 | 0.504239 | 0.720164 |
| 8412681 | 0.839464 | 0.651542 | 0.532033 | 0.500129 | 0.652824 |
| 1729 | 0.637176 | 0.632264 | 0.331246 | 0.450259 | 0.959805 |
| 1726 | 0.720164 | 0.689904 | 0.352666 | 0.490096 | 1.000000 |
| 3175484 | 0.598949 | 0.771740 | 0.403290 | 0.480850 | 0.571741 |

[cross_R2_R1.csv](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_19335/cross_R2_R1.csv)

|  | 8412684 | 8412681 | 1729 | 1726 | 3175484 |
| --- | --- | --- | --- | --- | --- |
| 8412681 | 0.839464 | 1.000000 | 0.577751 | 0.652824 | 0.577310 |
| 8412684 | 1.000000 | 0.839464 | 0.637176 | 0.720164 | 0.598949 |
| 1729 | 0.637176 | 0.577751 | 1.000000 | 0.959805 | 0.541393 |
| 3175484 | 0.598949 | 0.577310 | 0.541393 | 0.571741 | 1.000000 |
| 3175481 | 0.714078 | 0.651542 | 0.632264 | 0.689904 | 0.771740 |

[cross_R3_R2.csv](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_19335/cross_R3_R2.csv)

|  | 8412681 | 8412684 | 1729 | 3175484 | 3175481 |
| --- | --- | --- | --- | --- | --- |
| 8412681 | 1.000000 | 0.839464 | 0.577751 | 0.577310 | 0.651542 |
| 8412684 | 0.839464 | 1.000000 | 0.637176 | 0.598949 | 0.714078 |
| 3175484 | 0.577310 | 0.598949 | 0.541393 | 1.000000 | 0.771740 |
| 1729 | 0.577751 | 0.637176 | 1.000000 | 0.541393 | 0.632264 |
| 3175481 | 0.651542 | 0.714078 | 0.632264 | 0.771740 | 1.000000 |

</details>

**Raw analysis artifacts**

| Study or data | Available files |
| --- | --- |
| All DL19 queries and seeds | [additional_embeddings.npz](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/additional_embeddings.npz), [combined_embeddings.npz](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/combined_embeddings.npz), [missing_docids.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/missing_docids.csv), [retrieved_docids.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/retrieved_docids.csv), [retrieved_documents.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/retrieved_documents.csv), [semantic_similarity_per_query.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/semantic_similarity_per_query.csv), [semantic_similarity_per_seed.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/semantic_similarity_per_seed.csv), [semantic_similarity_std.csv](/scratch-shared/scur0915/embedding_analysis/dl19_all_queries_all_seeds/semantic_similarity_std.csv) |
| Passage filter | [redundancy_per_query.csv](/scratch-shared/scur0915/embedding_analysis/dl19_document_redundancy/redundancy_per_query.csv), [redundancy_per_seed.csv](/scratch-shared/scur0915/embedding_analysis/dl19_document_redundancy/redundancy_per_seed.csv) |
| Gold reachability | [gold_reachability_per_query.csv](/scratch-shared/scur0915/embedding_analysis/dl19_gold_reachability/gold_reachability_per_query.csv), [gold_reachability_per_seed.csv](/scratch-shared/scur0915/embedding_analysis/dl19_gold_reachability/gold_reachability_per_seed.csv) |
| Case studies | [all_query_metrics.csv](/scratch-shared/scur0915/embedding_analysis/dl19_five_query_case_studies/all_query_metrics.csv), [selected_expansions.json](/scratch-shared/scur0915/embedding_analysis/dl19_five_query_case_studies/selected_expansions.json), [selected_query_metrics.csv](/scratch-shared/scur0915/embedding_analysis/dl19_five_query_case_studies/selected_query_metrics.csv), [five_queries_ndcg10.pdf](/scratch-shared/scur0915/embedding_analysis/five_queries_ndcg10.pdf) |
| Pilot cosine matrices | [dl19_pilot_19335](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_19335), [dl19_pilot_all_seeds](/scratch-shared/scur0915/embedding_analysis/dl19_pilot_all_seeds) |
| Qrels and embeddings | [ground_truth_qrels.csv](/scratch-shared/scur0915/embedding_analysis/ground_truth_qrels.csv), [ground_truth_embeddings.npz](/scratch-shared/scur0915/embedding_analysis/ground_truth_embeddings.npz) |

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
