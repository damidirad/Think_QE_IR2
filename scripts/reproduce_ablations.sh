#!/bin/bash
# Component ablations and the lambda sweep with DeepSeek-R1-Distill-Qwen-14B on the seven BRIGHT domains.
# Run reproduce_main.sh for this model first: the full ThinkQE runs (and their rounds 1 and 2) are the references.
#   conda activate thinkqe_main; bash scripts/reproduce_ablations.sh            # all ablations, seeds 0 1 2
#   ONLY="noaccum nofilter" bash scripts/reproduce_ablations.sh                 # a subset
set -euo pipefail
MODEL=deepseek-ai/DeepSeek-R1-Distill-Qwen-14B
SEEDS=${SEEDS:-"0 1 2"}
BRIGHT=(biology earth_science economics psychology robotics stackoverflow sustainable_living)
declare -A ABL=(
  [nothink1r]="--no_thinking true --num_interaction 1"     # no thinking, 1 round, 2 samples
  [par1]="--num_interaction 1 --gen_num 1"                 # 1 round, 1 sample
  [par4]="--num_interaction 1 --gen_num 4"                 # 1 round, 4 samples (vs 2 rounds x 2)
  [par6]="--num_interaction 1 --gen_num 6"                 # 1 round, 6 samples (vs 3 rounds x 2)
  [noaccum]="--accumulate false"
  [nofilter]="--use_passage_filter false"
  [noboth]="--accumulate false --use_passage_filter false"
  [lam1]="--reqeat_weight 1"  [lam2]="--reqeat_weight 2"   # lambda in Eq. 1 (default 3 = main runs);
  [lam4]="--reqeat_weight 4"  [lam5]="--reqeat_weight 5"   # the argument name is the original code's spelling
  [lam6]="--reqeat_weight 6"
)
TAGS=${ONLY:-"nothink1r par1 par4 par6 noaccum nofilter noboth lam1 lam2 lam4 lam5 lam6"}
for tag in $TAGS; do for s in $SEEDS; do for d in "${BRIGHT[@]}"; do
  MODEL=$MODEL SEED=$s EXTRA="${ABL[$tag]}" ETAG=$tag bash scripts/run_thinkqe.sh "$d"
done; done; done
