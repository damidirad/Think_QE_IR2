#!/bin/bash
# On a login node, cache the encoder checkpoint for offline Snellius jobs.
#   bash snellius/setup_qwen_embeddings.sh --uv [Qwen/Qwen3-Embedding-0.6B]
set -euo pipefail
USE_UV=false
if [[ "${1:-}" == --uv ]]; then USE_UV=true; fi
source "$(dirname "$0")/common.sh"

if [[ "$USE_UV" == true ]]; then
    uv pip install --python "$(command -v python)" --target "$THINKQE_QWEN_TRANSFORMERS" \
        --no-deps 'transformers==4.51.3'
fi

HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 python - "${1:-Qwen/Qwen3-Embedding-0.6B}" <<'PY_SETUP'
import sys

from huggingface_hub import snapshot_download

path = snapshot_download(sys.argv[1], allow_patterns=["*.json", "*.txt", "*.safetensors"])
print(f"Cached embedding checkpoint at {path}")
PY_SETUP
