# AdaThinkQE results on BRIGHT

Seven production runs used local `Qwen/Qwen3.6-27B-FP8` through vLLM with seed 0, temperature 0.7, two samples per expansion round, five feedback passages, passage filtering, and accumulated expansions. BM25 is round 0. Ranking convergence stops at top-10 Jaccard ≥ 0.80, with a cap of three expansion rounds.

The local runs originally configured with lexical gain at 0.10 are reported as **ThinkQE (fixed 3 rounds), Qwen3.6-27B-FP8**. All 749 queries reached the cap and the seven-domain mean was 38.01 nDCG@10. The API reference in the table comes from a separate run. [Local baseline results and lexical-gain analysis](bright_lexical_gain/README.md)

## Retrieval quality

nDCG@10 ranges from 0 to 100. Each cell gives the mean followed by the population standard deviation (SD). Domain and pooled rows measure spread across queries. The macro row weights the seven domain means equally and its SD measures spread across those means. Δ is the signed ranking-convergence minus fixed-round API ThinkQE score, paired by query. Its SD is nonnegative. Each configuration uses one seed. Bold marks the highest displayed nDCG@10 in each row.

| BRIGHT domain | Queries | BM25 | AdaThinkQE (ranking convergence) | AdaThinkQE (lexical gain ≤ 0.50, replay) | AdaThinkQE (semantic novelty ≤ 0.050, replay) | ThinkQE (API, 3 rounds) | Δ ranking convergence − API ThinkQE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Biology | 103 | 18.45 (SD 26.45) | 56.40 (SD 35.92) | 56.43 (SD 35.84) | 56.14 (SD 36.11) | **56.69 (SD 35.47)** | -0.29 (SD 9.38) |
| Earth Science | 116 | 28.45 (SD 30.55) | 58.60 (SD 34.56) | 58.95 (SD 34.22) | **59.00 (SD 34.30)** | 58.05 (SD 34.30) | +0.55 (SD 12.98) |
| Economics | 103 | 16.45 (SD 29.10) | **29.40 (SD 34.10)** | 28.92 (SD 34.52) | 28.67 (SD 34.47) | 29.19 (SD 34.41) | +0.21 (SD 8.88) |
| Psychology | 101 | 13.42 (SD 27.34) | **40.97 (SD 36.57)** | 39.02 (SD 36.33) | 39.73 (SD 36.25) | 38.43 (SD 35.68) | +2.54 (SD 11.76) |
| Robotics | 101 | 10.91 (SD 21.49) | 22.57 (SD 30.64) | 21.36 (SD 29.47) | 21.63 (SD 30.03) | **23.59 (SD 31.87)** | -1.02 (SD 11.06) |
| Stack Overflow | 117 | 16.60 (SD 28.89) | **33.08 (SD 34.11)** | 31.31 (SD 33.07) | 31.39 (SD 33.08) | 30.40 (SD 33.71) | +2.68 (SD 13.52) |
| Sustainable Living | 108 | 16.13 (SD 26.69) | 28.81 (SD 32.77) | 29.16 (SD 31.96) | **29.40 (SD 32.20)** | 28.40 (SD 31.66) | +0.41 (SD 10.14) |
| **Seven-domain macro mean** | 749 | 17.20 (SD 5.13) | **38.55 (SD 13.04)** | 37.88 (SD 13.43) | 37.99 (SD 13.34) | 37.82 (SD 13.02) | +0.73 (SD 1.28) |
| **All queries pooled** | 749 | 17.40 (SD 27.94) | **38.76 (SD 36.56)** | 38.10 (SD 36.29) | 38.22 (SD 36.38) | 38.01 (SD 36.33) | +0.76 (SD 11.37) |

The fixed-round reference uses round-3 rankings from the separately generated Qwen3.6 API ThinkQE runs. Both conditions use the same domain queries and judgments. AdaThinkQE averages +0.73 nDCG@10 points across domains in this comparison. The runs used different serving backends and generation trajectories, so the score difference cannot be attributed to early stopping alone.

The lexical-gain column replays the 0.50 cutoff on the saved local Qwen3.6-27B-FP8 trajectories. It stops 596 queries after round 2 and saves 26.52% of expansion rounds. The seven-domain mean is **37.88 nDCG@10**, 0.13 points below the matched local fixed-three-round baseline of 38.01. [Lexical threshold replay](bright_lexical_gain/threshold_sweep.csv)

The semantic-novelty column replays the **0.050** cutoff on the same saved local trajectories using the prebuilt Reason-Embed passage vectors. Its seven-domain mean is **37.99 nDCG@10**, 0.02 points below the matched local baseline of 38.01. [Semantic threshold replay](bright_semantic_novelty/threshold_sweep.csv)

## Fixed-round ThinkQE by expansion round

These scores come from the local **ThinkQE (fixed 3 rounds)** run with Qwen3.6-27B-FP8 at seed 0. Round 0 applies BM25 to the original query. Rounds 1–3 apply BM25 after each expansion. All 749 queries completed every round. nDCG@10 is on a 0–100 scale, and the mean gives each split equal weight. Bold marks the highest score in each row.

![Fixed-round ThinkQE nDCG at 10 by round for all BRIGHT splits](bright_fixed_round_ndcg.png)

| BRIGHT split | Queries | Round 0 (BM25) | Round 1 | Round 2 | Round 3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Biology | 103 | 18.45 | 55.79 | **56.43** | 56.17 |
| Earth Science | 116 | 28.45 | 58.11 | **59.00** | 58.92 |
| Economics | 103 | 16.45 | 28.73 | **28.98** | 28.90 |
| Psychology | 101 | 13.42 | **39.23** | 38.98 | 38.67 |
| Robotics | 101 | 10.91 | 20.53 | **22.14** | 21.64 |
| Stack Overflow | 117 | 16.60 | 29.60 | 31.27 | **32.19** |
| Sustainable Living | 108 | 16.13 | 28.06 | 28.70 | **29.57** |
| **Seven-split mean** | **749** | 17.20 | 37.15 | 37.93 | **38.01** |

The first expansion improved nDCG@10 on every split and raised the mean by **19.95 points**. Rounds 2 and 3 added **0.86 points** combined. Stack Overflow and Sustainable Living improved from round 2 to round 3, while the other five splits peaked earlier. [Saved metrics and run paths](bright_lexical_gain/fixed_round_baseline.csv)

## Stopping and generation work

| BRIGHT domain | Ranking convergence stops in rounds 1 / 2 / 3 | Ranking convergence rounds | Lexical gain ≤ 0.50 stops in rounds 1 / 2 / 3 (replay) | Lexical gain rounds (replay) | Semantic novelty ≤ 0.050 stops in rounds 1 / 2 / 3 (replay) | Semantic novelty rounds (replay) | ThinkQE stops in rounds 1 / 2 / 3 | ThinkQE rounds |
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

## Threshold replay comparison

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

[Ranking sweep](bright_ranking_convergence/threshold_sweep.csv) · [Lexical sweep](bright_lexical_gain/threshold_sweep.csv) · [Semantic sweep](bright_semantic_novelty/threshold_sweep.csv)

## Early-stopping formulas

### Ranking convergence

Let $R_t$ be the set of document IDs in the top 10 results after round $t$, with $R_0$ taken from the original BM25 query. The Jaccard similarity between two consecutive rounds is

$$
J_t = \frac{|R_t \cap R_{t-1}|}{|R_t \cup R_{t-1}|}.
$$

The score measures top-10 membership overlap and ignores rank order within each set. If both sets are empty, the implementation sets $J_t=1$. The production run stops when $J_t \geq 0.80$.

### Lexical information gain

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

### Semantic novelty

Let $H_{t-1}=\bigcup_{i=0}^{t-1}R_i$ be the set of passage IDs from all earlier top-10 lists for the query, including BM25. Let $D_t=R_t\setminus H_{t-1}$ be the newly retrieved passage IDs and $E(d)$ the prebuilt Reason-Embed vector for passage $d$. For each new passage, the score measures its distance from the most similar passage already seen.

$$
N_t=\frac{1}{|D_t|}\sum_{d\in D_t}
\left(1-\max_{h\in H_{t-1}}\cos\!\big(E(d),E(h)\big)\right).
$$

The implementation sets $N_t=0$ when $D_t$ is empty. If there are new passages and the history is empty, the query continues. The replay in the results tables stops when $N_t\leq 0.050$.

All three rules check for an early stop after expansion rounds 1 and 2. A query that reaches round 3 stops at the cap. [Stopping implementation](../adathinkqe.py)

## Lexical information gain on BRIGHT

The gray curves show the seven split distributions. Each colored curve averages the seven split distributions equally at each gain value. Round 0 compares the original query against empty vocabulary history, giving a reference of 1.0 for every split. The dotted line marks the reported cutoff of 0.50.

![Aggregate BRIGHT lexical-gain distributions with gray split curves and colored round means](bright_lexical_gain/all_splits.png)

[Per-split plots and full threshold sweep](bright_lexical_gain/README.md)

## Ranking convergence on BRIGHT

This replay applies top-10 Jaccard stopping to the saved **ThinkQE (fixed 3 rounds), Qwen3.6-27B-FP8** rankings. Across the seven splits, mean similarity rose from **0.295** in round 1 to **0.801** in round 2 and **0.881** in round 3. Round 1 compares with BM25. Round 0 is a self-comparison reference at 1.0. The gray curves show individual splits, and each colored curve gives the equal-weight split mean for its round.

![Top-10 Jaccard across BRIGHT, with gray split curves and colored mean curves](bright_ranking_convergence/all_splits.png)

With two top-10 lists, sharing nine document IDs gives Jaccard $9/11=0.818$, so 0.80 allows one document to change. A threshold of 0.90 requires all ten IDs to match and is equivalent to 1.00 in this replay. These one-seed estimates use the same generation trajectories at every cutoff. The production ranking-convergence runs used a separately generated trajectory, which is why the replay work and scores differ from the production results above.

[Per-split plots and mean similarities](bright_ranking_convergence/README.md) · [Full threshold sweep by split](bright_ranking_convergence/threshold_sweep.csv)

## Semantic novelty on BRIGHT

The replay uses the fixed-three-round Qwen3.6-27B-FP8 trajectories and the published **Reason-Embed Qwen3 4B** passage vectors. For each newly retrieved top-10 passage, the score takes one minus its highest cosine similarity to that query's previous top-10 passages. The mean across newly retrieved passages is the stopping score. A round with no new passage IDs scores zero.

Mean novelty across splits fell from **0.138** in round 1 to **0.061** in round 2 and **0.031** in round 3. The gray curves show the individual splits and the colored curves weight each split equally. Round 0 is a zero-valued reference comparing the BM25 top 10 with itself. The dotted line marks the reported cutoff of 0.050.

![Semantic novelty distributions on BRIGHT with gray split curves and colored round means](bright_semantic_novelty/all_splits.png)

These are replay estimates on one seed. The 0.15 cutoff is the current default. At 0.05, the replay saved 19.58% of expansion rounds with a 0.02-point drop in mean nDCG@10.

[Per-split plots and mean scores](bright_semantic_novelty/README.md) · [Full threshold sweep by split](bright_semantic_novelty/threshold_sweep.csv)

## Evaluation and sources

Per-query scores come from `trec_eval -c -q -m ndcg_cut.10` using the working-tree BRIGHT qrels. The inputs are `bm25-aug0_result_retrieval.trec` and `final_result_retrieval.trec` in the ranking-convergence runs and `bm25-aug3_result_retrieval.trec` in the fixed-round runs. The evaluator reproduced every saved domain mean. For scores or stopping rounds $x_i$, population variance is $\sum_i (x_i - \bar{x})^2/n$, and standard deviation is its square root. Here $n$ counts queries in the domain or pooled rows and domains in the macro row. Production stopping rounds come from `adaptive_summary.json`. Replay scores and stopping rounds come from the linked threshold sweeps and the saved per-query round scores. The Psychology run reused saved generations after a Lucene clause-limit failure. [AdaThinkQE outputs](/scratch-shared/araudvee/thinkqe/outputs) · [Fixed-round ThinkQE outputs](/scratch-shared/scur0920/thinkqe/outputs)

The semantic-novelty and lexical-gain table entries are full-domain replays. The earlier smoke jobs were exploratory.
