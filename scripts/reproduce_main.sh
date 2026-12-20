#!/bin/bash
# Main reproduction: one model, three seeds, DL19 + DL20 + seven BRIGHT domains (27 runs). From the repo root:
#   conda activate thinkqe_main;  bash scripts/reproduce_main.sh deepseek-ai/DeepSeek-R1-Distill-Qwen-14B
#   conda activate thinkqe_main;  bash scripts/reproduce_main.sh open-thoughts/OpenThinker2-7B
#   conda activate thinkqe_main;  bash scripts/reproduce_main.sh microsoft/Phi-4-reasoning
#   conda activate thinkqe_qwen3; bash scripts/reproduce_main.sh Qwen/Qwen3-8B
#   conda activate thinkqe_qwen3; bash scripts/reproduce_main.sh Qwen/Qwen3-14B
# Phi-4-reasoning ends its reasoning with "</think>" without the newline the original parser expects, so its runs
# use --think_split "</think>" (folder tag "thinksplit"); this script adds that automatically, and also runs it
# without the fix (tag-free folders) when PHI_ASIS=true, for `significance.py --preset phi`.
# SEEDS="0" for a single seed. Runs are sequential; on a cluster, submit run_thinkqe.sh calls as separate jobs.
set -euo pipefail
MODEL=${1:?usage: bash scripts/reproduce_main.sh <hf_model_id>}
SEEDS=${SEEDS:-"0 1 2"}
DATASETS=(dl19 dl20 biology earth_science economics psychology robotics stackoverflow sustainable_living)
for s in $SEEDS; do for d in "${DATASETS[@]}"; do
  if [[ $MODEL == *Phi-4-reasoning* ]]; then
    MODEL=$MODEL SEED=$s EXTRA='--think_split "</think>"' ETAG=thinksplit bash scripts/run_thinkqe.sh "$d"
    [ "${PHI_ASIS:-false}" = true ] && MODEL=$MODEL SEED=$s bash scripts/run_thinkqe.sh "$d"
  else
    MODEL=$MODEL SEED=$s bash scripts/run_thinkqe.sh "$d"
  fi
done; done
