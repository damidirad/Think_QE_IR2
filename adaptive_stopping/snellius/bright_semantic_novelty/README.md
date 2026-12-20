# Semantic novelty distributions on BRIGHT

This one-seed replay uses the local fixed-three-round Qwen3.6-27B-FP8 rankings for all 749 queries across the seven evaluated BRIGHT splits. The document encoder for the published passage vectors was `hanhainebula/reason-embed-qwen3-4b-0928`. All 12 archives from the pinned release were checksum-verified and extracted under `/scratch-shared/araudvee/thinkqe/bright_embeddings/reason-embed-qwen3-4b-0928`. Every top-10 passage ID in the seven evaluated splits resolved to a prebuilt vector. The analysis uses the same scoring function as AdaThinkQE. [Published index release](https://huggingface.co/datasets/castorini/prebuilt-indexes-bright/tree/3d6370ba43a5f5b805eb8f544e1cf43ce472d702/faiss-flat/reason-embed-qwen3-4b-0928) · [Scoring implementation](../../adathinkqe.py)

## Distributions by round

Each cumulative curve gives the share of queries at or below a novelty cutoff. The plots share axes, and the aggregate weights each split equally. Round 0 is a self-comparison reference at zero. The dotted line marks the reported cutoff of 0.050. Round 3 is scored for the distribution analysis and remains the final round in the stopping replay. [All eight plots in one PDF](semantic_novelty_distributions.pdf)

| BRIGHT split | Queries | Round 0 reference | Round 1 mean | Round 2 mean | Round 3 mean | Plot |
|---|---:|---:|---:|---:|---:|---|
| Biology | 103 | 0.000 | 0.149 | 0.054 | 0.031 | [PNG](biology.png) |
| Earth Science | 116 | 0.000 | 0.133 | 0.058 | 0.028 | [PNG](earth_science.png) |
| Economics | 103 | 0.000 | 0.110 | 0.047 | 0.022 | [PNG](economics.png) |
| Psychology | 101 | 0.000 | 0.150 | 0.062 | 0.035 | [PNG](psychology.png) |
| Robotics | 101 | 0.000 | 0.143 | 0.073 | 0.038 | [PNG](robotics.png) |
| Stack Overflow | 117 | 0.000 | 0.141 | 0.068 | 0.039 | [PNG](stackoverflow.png) |
| Sustainable Living | 108 | 0.000 | 0.140 | 0.069 | 0.023 | [PNG](sustainable_living.png) |
| **Equal-weight split mean** | **749** | **0.000** | **0.138** | **0.061** | **0.031** | [PNG](all_splits.png) |

There were no newly retrieved top-10 passages for **5**, **289**, and **517** queries in rounds 1, 2, and 3 respectively. This explains the growing share of zero scores as document IDs recur across rounds. The sweep evaluates cutoffs in increments of 0.005 through 0.385, which covers all observed scores. Retrieval quality weights splits equally, and expansion-round savings count every query equally.

[Per-query scores and unseen-passage counts](query_novelty.csv) · [Round summaries](round_summary.csv) · [Threshold sweep by split](threshold_sweep.csv) · [Threshold table in the BRIGHT report](../ADATHINKQE_BRIGHT_RESULTS.md#threshold-replay-comparison)
