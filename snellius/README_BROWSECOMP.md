# ThinkQE on BrowseComp-Plus: why, what we found, what it means

- **Retrieval:** ThinkQE with DeepSeek-R1-0528-Qwen3-8B on a local vLLM, and BM25 as the retriever.
- **Answers:** Qwen3.6 reads the retrieved documents and gpt-oss-120b judges the answers, both through the UvA LiteLLM
  proxy, which the supervisor approved for this.
- **Runs:** all single-seed (seed 0).
- **Details:** the full tables, settings and job ids are in `snellius/RESULTS_Qwen3.6.md` (section 2b and section 3).
  The per-query log analysis is produced by `python snellius/browsecomp_rounds.py`.

**Data handling:** BrowseComp-Plus questions, answers and documents must stay off the web. This file gives only
aggregate numbers and query ids. The examples file with text, `outputs/browsecomp_rounds_examples.md`, is private and
gitignored; do not commit or share it.

## Why BrowseComp-Plus is interesting for ThinkQE

BrowseComp (OpenAI, 2025) is built for web-browsing agents. Each question describes an obscure entity only through
several indirect constraints (a place, a decade, a relative's job), so the answer is short and easy to check but very
hard to find. BrowseComp-Plus (Tevatron, arXiv 2508.06600) makes it reproducible:

| | |
|---|---|
| Queries | 830, averaging 99 words |
| Corpus | 100,195 web pages, about 5,200 words each |
| Evidence documents | 6.1 per query; human-verified pages needed to answer |
| Gold documents | 2.9 per query; the evidence pages that contain the answer, a subset of the evidence |
| Hard negatives | about 76 per query; similar but wrong pages mined from search |

This makes it a stress test for ThinkQE's central idea: improving the query by reading what was retrieved.
- **A hard first retrieval.** On CRUX and BRIGHT the first BM25 ranking already contains relevant material. Here it
  almost never does, so we can see what the feedback loop does when it starts from almost nothing.
- **Many documents to combine.** The answer needs several pages. A method that explores the corpus over several rounds
  should help, if anything does.
- **Retrieval and answering can be separated.** Evidence and gold labels measure retrieval; a fixed reader measures
  whether better retrieval leads to more correct answers.
- **Facts the model rarely knows.** Unlike CRUX and CAsT, the LLM can seldom guess the answer, so any gain has to come
  from the corpus.

## Retrieval results

| Round | Evidence nDCG@10 | Evidence R@5 | Evidence R@1000 | Gold nDCG@10 | Gold R@5 | Gold R@10 | Gold R@1000 |
|---|---|---|---|---|---|---|---|
| 0 (BM25) | 1.63 | 1.18 | 13.65 | 1.66 | 1.39 | 2.06 | 17.28 |
| 1 | 1.80 | 1.31 | 13.09 | 1.96 | 2.10 | 2.58 | 17.74 |
| 2 | 1.91 | 1.38 | 12.28 | 2.23 | 2.14 | 2.82 | 16.05 |
| 3 | 2.05 | 1.50 | 12.17 | 2.48 | 2.53 | 3.13 | 16.05 |
| Change, round 0 → 3 (p) | +25% (0.10) | +27% (0.13) | **−11% (0.002)** | **+50% (0.033)** | **+82% (0.007)** | **+52% (0.024)** | −7% (0.13) |

p: paired randomisation test over the 830 queries, uncorrected. With Holm correction over these metrics, gold R@5 gives
p = 0.06.

- **Both systems are near the floor.** Single-shot BM25 cannot match a 99-word puzzle to the right pages: the gold
  page is in the top 5 for only 24 of 830 queries. Our round 0 is identical to the BrowseComp-Plus BM25 baseline.
- **ThinkQE improves the top of the ranking for gold pages.** 17 queries gain a gold page in the top 5 and 8 lose one,
  so the count goes from 24 to 33 queries. Evidence pages improve less, and the change is not significant.
- **Deep recall gets worse.** 143 queries lose evidence from the top 1,000 and 79 gain. The accumulated expansions pull
  the query away from some of the original constraints.

### How the rounds work, from the logs

- **The feedback loop rarely starts.** ThinkQE learns from the top 5 passages, and BM25 puts any evidence there for
  only 40 of 830 queries (under 5%). In round 1 the LLM reads 0.05 evidence pages per query.
- **When it starts, it works like on CRUX** (13 of the 17 queries that gain).
  - Round 1's expansion, written without relevant passages, lifts a gold page into the top 5.
  - Round 2 reads it, often writes the answer into the expansion, and the page moves to rank 1. Gold ranks in rounds
    0 / 1 / 2 / 3: query 149: 32 / 1 / 1 / 1; 64: 15 / 5 / 1 / 1; 395: 13 / 3 / 1 / 1; 1096: 443 / 9 / 6 / 1.
- **Climbs without feedback.** In queries 241 and 715 the gold page rises with no evidence read at all (715: absent →
  rank 3). The accumulated expansions slowly shift the query.
- **Losses come from accumulation.** In all 8 queries that lose a gold page, BM25 had it at rank 1–5 and the LLM read
  it in round 1. Over the next rounds the page slides down. For example, query 15 goes 1 → 5 → 8 → 21, and query 850
  drops even though the model had written the answer. Our reading is that the specific constraint words lose weight
  against about 1,200 words of new expansion per round. We have confirmed the drops in the logs, but not this
  mechanism.
- **The model rarely knows the answer.** An expansion contains the gold answer in only 9–12 queries per round, mostly
  after reading a gold page that was already retrieved.
- **No generation failures:** all 4,980 generations finished normally and contain the `</think>` split.

## RAG results

The same reader answers from ThinkQE's top 5 (round 3), from BM25's top 5 (round 0), or with no documents. It uses
BrowseComp-Plus's prompt and grader, with each document cut to its first 512 tokens.

| Condition | Accuracy | Correct | Calibration error | Gold page in top 5 | Empty answers (32K cap / API error) |
|---|---|---|---|---|---|
| Closed book | 1.2 | 10 | 59.5 | – | 108 (73 / 35) |
| BM25 top 5 | 2.7 | 22 | 56.5 | 24 queries | 86 (73 / 7) |
| ThinkQE top 5 | 2.7 | 22 | 56.5 | 33 queries | 79 (64 / 12) |

- **Documents help:** both rankings double closed-book accuracy (p = 0.023, McNemar).
- **Overall, ThinkQE and BM25 tie** (12 / 12 discordant queries, p = 1.00).
- **The tie hides a real effect.** Split by where the gold page is:

  | Queries | Count | Correct with BM25 | Correct with ThinkQE |
  |---|---|---|---|
  | Gold in the top 5 only with ThinkQE | 17 | 0 | **6** |
  | Gold in the top 5 only with BM25 | 8 | **4** | 1 |
  | Gold in the top 5 with both | 16 | 8 | 7 |
  | Gold in neither | 789 | 10 | 8 |

  Where ThinkQE's ranking differs, it gains 6 correct answers and loses 3. In the other 789 queries, correct answers
  come from luck or memory and differ by 2 in either direction. With so few affected queries, the overall accuracy
  cannot show the effect.
- **The answer has to be in the documents:** with a gold page in the top 5 the reader is right 39–50% of the time;
  without one, about 1%.
- **The reader struggles too:** it reasons for 11–12K tokens per answer, and 8–9% of answers hit the 32K-token cap and
  come back empty. With about 65% mean confidence at 1–3% accuracy, it is badly overconfident.
- **Context:** the BrowseComp-Plus paper reports 3.5% (Qwen3-32B) and 28.7% (gpt-oss-120b) for search agents with BM25.
  Those agents search many times, while our setup reads one fixed top 5, so the numbers are not directly comparable.

## Conclusions

1. **ThinkQE improves where the answer page ranks, even on this benchmark.** Gold R@5 rises by 82%, and 17 queries
   gain a gold page in the top 5 while 8 lose one. The gain reaches the answers in the queries it affects (+6 / −3
   correct). The effect is small in absolute terms: 25 of 830 queries change.
2. **The feedback loop needs a foothold.** ThinkQE works when the first retrieval contains a useful page: round 1
   brings a gold page into the top 5, the model reads it, and the next query homes in on it. When the first retrieval
   is almost empty, which happens for over 95% of BrowseComp-Plus queries, there is nothing to learn from.
   - CRUX shows the same pattern: rounds matter only when a useful passage reaches the top 5.
3. **Accumulation cuts both ways.** It moves some pages up over the rounds, but it also pushes out pages BM25 had
   already ranked first, and it lowers deep recall (evidence R@1000 −11%).
4. **The final answer accuracy cannot measure the retrieval gain here.** Retrieval-level metrics and a split by gold
   presence are needed. The headline "2.7% vs 2.7%" alone would wrongly suggest that ThinkQE has no effect.
5. **What would help:**
   - a stronger first stage, such as a dense retriever, so the loop has evidence to start from;
   - splitting the question into its constraints and searching for each;
   - keeping the original query's constraint words weighted as expansions accumulate;
   - stopping once a gold-looking page is found.
6. **Caveats:**
   - Single seed.
   - The expansion model (DeepSeek-R1-0528-Qwen3-8B) differs from the CRUX runs' Qwen3.6. A Qwen3.6-backbone run was
     stopped because of proxy outages.
   - Documents are cut to 512 tokens for both the expansion model and the reader, although the pages average about
     5,200 words.
   - With 25 affected queries, all differences between ThinkQE and BM25 are fragile.
