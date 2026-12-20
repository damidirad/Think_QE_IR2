# Data locations

## Repository outputs

Processed results and figures for DL19 and DL20 are available
in the following directories:

- `data/`: per-query effectiveness scores.
- `results/`: retrieval dynamics and statistical comparisons.
- `figures/`: comparative visualisations.

See the [README](README.md) for the experimental configuration,
main findings and result files.

## Local experimental outputs

The non-accumulation experiments were executed locally using
the Qwen3.6 API and the `thinkqe_api` Python environment.

Original retrieval runs, generation responses, trajectories
and run configurations:

- `~/thinkqe_local/outputs/dl19_Qwen3.6__noaccum_batched_s0/`
- `~/thinkqe_local/outputs/dl20_Qwen3.6__noaccum_batched_s0/`

Document collection, embedding archives and semantic analysis:

- `~/thinkqe_backups/retrieval_analysis/dl19_Qwen3.6_noaccum_k5_s0_r0-1-2-3/`
- `~/thinkqe_backups/retrieval_analysis/dl20_Qwen3.6_noaccum_k5_s0_r0-1-2-3/`

## Snellius resources

The original standard retrieval analysis outputs and the
non-accumulation embedding extraction are stored under:

- `/scratch-shared/scur0915/retrieval_analysis/`

The original SBERT FAISS index is stored at:

- `/scratch-shared/scur0915/msmarco-sbert/`

Selective embedding extraction was performed on Snellius.
The remaining non-accumulation analyses were performed locally.

## Reproducibility

Processed CSVs and figures can be inspected directly in
the repository. Reproducing the complete analysis from
raw retrieval runs requires access to the experimental
artifacts and embedding resources listed above.

Absolute paths are environment-specific and should be
adjusted when reproducing the analysis on another system.
