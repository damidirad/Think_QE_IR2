# ThinkQE on CoverageBench: why, what we found, what it means

Backbone: Qwen3.6 (UvA LiteLLM API); retrieval with BM25. All runs are single-seed (seed 0). The full tables, settings and
job ids are in `snellius/RESULTS_Qwen3.6.md` (sections 2d, 2e and 3). The per-topic log examples are in
`snellius/crux_rounds_examples.md`.

## Why CoverageBench is interesting for ThinkQE

ThinkQE claims more than higher relevance. Over several rounds it reads retrieved passages and accumulates expansions,
and a redundancy filter makes it read new passages each round. The point of this design is to explore the corpus and
bring in information the original query misses. Standard benchmarks such as TREC DL and BRIGHT score only whether the
top documents are relevant. They cannot tell whether those documents cover *different* parts of the information need.

CoverageBench (arXiv 2603.20034) can. For each topic it lists nuggets, the sub-questions a complete answer must address,
and links each nugget to the passages that support it. So we can count, round by round, which nuggets the top 20
passages cover:
- **α-nDCG@20** rewards nuggets that are new at their rank.
- **StRec@20** is the share of a topic's nuggets covered.

We can also check whether the extra coverage reaches a generated report.

The CRUX part fits ThinkQE well. Its topics are report-style requests with several aspects, for example "report on a
UK hospital sued after a staff error: the mistake, the patient's condition, the hospital's response, the
investigations". It has 100 MultiNews and 50 DUC04 topics over one 565,015-passage news corpus, with 10 and 15
sub-questions per topic. Because ThinkQE's trajectory logs record every round's passages and expansions, each newly
covered nugget can be traced to the passage and the expansion that brought it in.

## What we found on CRUX

**ThinkQE retrieves substantially more nuggets than BM25.** Almost all of the gain comes from the first round:

| | MultiNews: BM25 | MultiNews: ThinkQE (round 1 / 3) | DUC04: BM25 | DUC04: ThinkQE (round 1 / 3) |
|---|---|---|---|---|
| α-nDCG@20 | 46.9 | 57.8 / 59.6 | 47.6 | 61.2 / 60.1 |
| StRec@20 | 63.4 | 72.9 / 74.4 | 65.9 | 76.4 / 74.4 |
| Nuggets gained / lost in round 1 | | +93 / −17 | | +93 / −18 |

- **Significance:** round 1 is significant on both sets (p < 0.001).
- **Against reranking:** ThinkQE beats the Qwen3 reranker on BM25's top 100. It is level with or ahead of Rank1, a
  reasoning reranker.
- **Against dense retrieval:** it stays about 5 α-nDCG@20 points behind Qwen3-8B.

**Later rounds rarely find new facts.**
- Rounds 2–3 bring in only 13 of 784 (MultiNews) and 10 of 711 (DUC04) nuggets that were not in the top 20 before.
  17 of these 23 come from a single passage crossing the rank-20 cut-off.
- Each round the model reads passages further down the ranking, and these contain less and less new information.
  The nuggets in passages it had not read before fall from 382 to 149 to 21 on MultiNews.
- The full feedback loop, in which the model reads a relevant passage, corrects its query and retrieves more, gives a
  large gain in one topic (multi_news-test-1942). Round 1 invented the wrong case but still lifted two correct
  passages into the top 5. Round 2 took the case's names from them ("Salford Royal", "William Hannah"), and coverage
  went from 5 to 10 of 10 nuggets.

**DUC04's decline after round 1 is a pipeline failure, not query drift.**
- In one topic a sample hit the token limit without `</think>`. The original extraction code then uses the whole
  15,725-word reasoning trace as the expansion, and accumulation keeps it in the query, so α-nDCG@20 falls from 83.5
  to 0.
- 7 of 150 topics have such a cut-off trace. Without them, DUC04 is flat after round 1: 59.9 / 60.6 / 60.5.

**Better retrieval gives more complete reports when the facts are not in the model's memory.** Qwen3.6 wrote a
300-word report from the top 20 passages, and gpt-oss-120b checked each sub-question with CRUX's answerability prompt:

| Report coverage | MultiNews | DUC04 |
|---|---|---|
| Closed book | 27.1 | 28.3 |
| BM25 top 20 | 56.4 | 50.9 |
| ThinkQE top 20 | **61.1** (+4.7, p = 0.009) | **54.0** (+3.1, p = 0.15) |

The sub-questions ask for specific news details, so documents roughly double coverage. Our judge agrees with the CRUX
authors' judge on 92–93% of decisions.

**Contrast with CAsT 2020** (25 topics, 38.4M web passages):
- ThinkQE again raises retrieval coverage: α-nDCG@20 rises from 34.8 to 45.6 and StRec@20 from 60.3 to 67.1.
- The reports do not improve: 43.7 closed book, 43.9 BM25, 41.6 ThinkQE. The sub-questions are general knowledge,
  which the model already has, and the extra passages are mostly redundant.
- One targeted passage per sub-question does raise coverage to 61.1.

## Conclusions

1. **ThinkQE finds more of the needed information than BM25,** on all three CoverageBench sets and by a large margin.
   It is a good tool for coverage, not only for relevance.
2. **The gain is a first-round effect.** One expansion that rewrites a short request into a long text in the topic's
   vocabulary brings in most of the missing nuggets. Further rounds add new facts only in rare cases, when retrieved
   passages correct a wrong first expansion. Otherwise they act like extra samples, with gains and losses of similar
   size.
3. **Better coverage helps answers only when the model needs the documents.** It does on news (CRUX) and does not on
   general-knowledge questions (CAsT). Coverage at retrieval level is necessary for better reports, but not
   sufficient.
4. **Practical consequences:**
   - Discard samples that hit the token limit; this removes the largest regressions.
   - Stop after a round that brings no unseen relevant passages; this would save most of rounds 2–3.
5. **Caveats:**
   - Single seed.
   - The qrels are made by an LLM and are per source cluster.
   - The topic sets are small (50 DUC04, 25 CAsT topics), so differences of 1–2 points are noise.
   - We have not tested whether round 1 works because of the retrieved passages or only because of the long rewrite.
     A round 1 without passages in the prompt would answer this.
