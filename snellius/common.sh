# Sourced by the other scripts.
# Big files go to scratch-shared (home is 200 GB). Scratch is cleaned after
# ~14 days without access: copy results you want to keep.
export WORK=/scratch-shared/$USER/thinkqe
export HF_HOME=$WORK/hf_cache
# Isolate Qwen3's newer Transformers from the vLLM reproduction environment.
export THINKQE_QWEN_TRANSFORMERS="$WORK/qwen-transformers-4.51.3"
export PYSERINI_CACHE=$WORK/pyserini_cache
export MODEL=${MODEL:-deepseek-ai/DeepSeek-R1-Distill-Qwen-14B}   # model used in the paper
mkdir -p "$WORK" "$HF_HOME" "$PYSERINI_CACHE"

# Callers source this file without arguments so the leading flag is consumed
# before they read their model or dataset arguments.
if [ "${1:-}" = --uv ] || [ "$MODEL" = Qwen/Qwen3.6-27B-FP8 ]; then
  if [ "${1:-}" = --uv ]; then shift; fi
  repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
  venv_dir="$repo_root/.venv"
  if [ "$MODEL" = Qwen/Qwen3.6-27B-FP8 ]; then
    venv_dir="$WORK/qwen36-vllm"
  fi
  if [ ! -x "$venv_dir/bin/python" ] || [ ! -r "$venv_dir/bin/activate" ]; then
    echo "ERROR: missing uv environment at $venv_dir" >&2
    return 1
  fi

  set +u  # module scripts use unset variables
  module load 2023 Java/11.0.20
  JAVA_HOME=$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")
  export JAVA_HOME
  export JVM_PATH="$JAVA_HOME/lib/server/libjvm.so"
  source "$venv_dir/bin/activate"
  set -u

  case "$MODEL" in
    Qwen/Qwen3.6-27B-FP8)
      export THINKQE_MAX_NUM_SEQS="${THINKQE_MAX_NUM_SEQS:-32}" PYTHONFAULTHANDLER=1 PYTHONUNBUFFERED=1
      export VLLM_USE_FLASHINFER_SAMPLER=0
      cuda_dir=$(find "$venv_dir/lib" -maxdepth 6 -type d -path '*/site-packages/nvidia/cu13' -print -quit)
      if [ -x "$cuda_dir/bin/nvcc" ]; then export CUDA_HOME="$cuda_dir"; fi
      if [ -f "$JAVA_HOME/lib/libjsig.so" ]; then
        export LD_PRELOAD="$JAVA_HOME/lib/libjsig.so${LD_PRELOAD:+:$LD_PRELOAD}"
      fi ;;
    *Qwen3.8*) export THINKQE_TEXT_ONLY=1 THINKQE_MAX_NUM_SEQS=256 VLLM_USE_FLASHINFER_SAMPLER=0 PYTHONFAULTHANDLER=1 ;;
  esac
  echo "Using $(command -v python) (uv)"
  return 0
fi

# Qwen3 models need the newer environment
case "$MODEL" in
  *R1-Distill*) CONDA_ENV=thinkqe_310 ;;
  *Qwen3.8*)    CONDA_ENV=thinkqe_qwen38; export THINKQE_TEXT_ONLY=1 THINKQE_MAX_NUM_SEQS=256 VLLM_USE_FLASHINFER_SAMPLER=0 CUDA_HOME=$HOME/.conda/envs/thinkqe_qwen38/lib/python3.10/site-packages/nvidia/cu13 LD_PRELOAD=/home/scur0900/.conda/envs/thinkqe_qwen38/lib/server/libjsig.so PYTHONFAULTHANDLER=1 ;;   # extension: Qwen3.8 (Aug 2026), current vLLM, text only
  *)            CONDA_ENV=thinkqe_qwen3 ;;
esac

set +u  # module/conda scripts use unset variables
module purge
module load 2023
module load Anaconda3/2023.07-2
source "$(conda info --base)/etc/profile.d/conda.sh"
# fully deactivate whatever was active in the calling shell, then activate cleanly
while [ "${CONDA_SHLVL:-0}" -gt 0 ]; do conda deactivate; done
conda activate $CONDA_ENV
set -u
case "$(which python)" in
  *"/envs/$CONDA_ENV/"*) echo "Using $(which python)" ;;
  *) echo "ERROR: env $CONDA_ENV not active (python is $(which python))"; exit 1 ;;
esac
