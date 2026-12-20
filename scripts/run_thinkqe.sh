#!/bin/bash
# One ThinkQE run on one dataset, with the original hyperparameters. From the repo root:
#   MODEL=deepseek-ai/DeepSeek-R1-Distill-Qwen-14B bash scripts/run_thinkqe.sh dl19
#   MODEL=... SEED=1 bash scripts/run_thinkqe.sh biology        # or any BRIGHT domain, dl20
# Environment variables:
#   MODEL   Hugging Face model id (required)
#   SEED    vLLM seed (default 0). We use 0, 1, 2.
#   BATCH   true (default): one vLLM call per round for all queries. false: one call per query, as in the original code.
#   EXTRA   extra thinkqe.py arguments for ablations; needs ETAG, a short label added to the output folder name
#           e.g. EXTRA='--accumulate false' ETAG=noaccum
# Output: $THINKQE_OUT/<dataset>_<model>__[<ETAG>_]batched_s<SEED>/  (one TREC run, metrics and generations per round)
# Hardware: one GPU with >= 80 GB for the 14B models with the 32k context the code requests
# (vLLM tensor-parallelises over all visible GPUs, e.g. 2x 40 GB also works).
set -euo pipefail
source scripts/common.sh
DATASET=${1:?usage: MODEL=<hf_id> bash scripts/run_thinkqe.sh <dl19|dl20|bright_domain>}
MODEL=${MODEL:?set MODEL to a Hugging Face model id}
BATCH=${BATCH:-true}; SEED=${SEED:-0}; EXTRA=${EXTRA:-}; ETAG=${ETAG:-}
if [ -n "$EXTRA" ] && [ -z "$ETAG" ]; then echo "ERROR: set ETAG when using EXTRA"; exit 1; fi
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-1} TRANSFORMERS_OFFLINE=${TRANSFORMERS_OFFLINE:-1}

case $DATASET in
  dl19) DATA_ARGS=(--index msmarco-v1-passage --topics dl19-passage --max_demo_len 128) ;;
  dl20) DATA_ARGS=(--index msmarco-v1-passage --topics dl20 --qrels dl20-passage --max_demo_len 128) ;;
  biology|earth_science|economics|psychology|robotics|stackoverflow|sustainable_living)
        # thinkqe.py detects BRIGHT by the string "bright" in --topics, so keep the data under ./bright/
        DATA_ARGS=(--index ./bright/data/pyserini_indexes/$DATASET
                   --topics ./bright/data/pyserini_queries/$DATASET.tsv
                   --qrels ./bright/data/pyserini_qrels/$DATASET.tsv
                   --max_demo_len 512) ;;
  *) echo "Unknown dataset $DATASET"; exit 1 ;;
esac

TAG=""; [ -n "$ETAG" ] && TAG="${ETAG}_"
[ "$BATCH" = "true" ] && TAG="${TAG}batched_"
{ [ "$BATCH" = "true" ] || [ "$SEED" != "0" ] || [ -n "$ETAG" ]; } && TAG="__${TAG}s${SEED}"
eval "EXTRA_ARR=($EXTRA)"   # keeps quoted values like --think_split "</think>" intact
OUT=$THINKQE_OUT/${DATASET}_$(basename "$MODEL")${TAG}
echo "Dataset=$DATASET  Model=$MODEL  Batch=$BATCH  Seed=$SEED  Extra=[$EXTRA]  Output=$OUT"

python thinkqe.py \
    --expansion_method thinkqe \
    --threads 16 --batch-size 128 \
    "${DATA_ARGS[@]}" \
    --answer_key contents \
    --bm25 --disable_bm25_param \
    --trec_python_path "$(which python)" \
    --generation_model "$MODEL" \
    --num_interaction 3 \
    --keep_passage_num 5 \
    --gen_num 2 \
    --use_passage_filter true \
    --output_dir "$OUT" \
    --overwrite_output_dir \
    --temperature 0.7 \
    --write_top_passages \
    --accumulate true \
    --batch_generation "$BATCH" \
    --seed "$SEED" \
    ${EXTRA_ARR[@]+"${EXTRA_ARR[@]}"}

echo "$EXTRA" > "$OUT/extra_args.txt"   # read by collect_results.py
echo "=== Final metrics ==="
cat "$(ls "$OUT"/bm25-aug*_result_retrieval.trec.metrics.json | sort -V | tail -1)"
