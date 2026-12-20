# Sourced by the other scripts. Edit or override with environment variables.
export THINKQE_OUT=${THINKQE_OUT:-$PWD/outputs}       # run folders go here
export HF_HOME=${HF_HOME:-$HOME/.cache/huggingface}    # model weights
export VLLM_WORKER_MULTIPROC_METHOD=spawn
if [ -z "${JAVA_HOME:-}" ]; then echo "WARNING: JAVA_HOME is not set; Pyserini needs Java 11 (see scripts/setup_env.sh)"; fi
