#!/bin/bash
# Creates the two conda environments used in the paper (needs conda and internet).
#   bash scripts/setup_env.sh          -> env "thinkqe_main"  (R1-Distill-Qwen-14B, OpenThinker2-7B, Phi-4-reasoning; vLLM 0.7.3)
#   bash scripts/setup_env.sh qwen3    -> env "thinkqe_qwen3" (Qwen3-8B, Qwen3-14B; vLLM 0.8.5)
# Exact package versions are in env/requirements_*.txt (pip freeze of the environments we ran).
set -eo pipefail
if [ "${1:-}" = "qwen3" ]; then ENV=thinkqe_qwen3; REQ=env/requirements_qwen3.txt
else ENV=thinkqe_main; REQ=env/requirements_main.txt; fi

source "$(conda info --base)/etc/profile.d/conda.sh"
conda create -y -n $ENV python=3.10
conda activate $ENV
conda install -y -c conda-forge openjdk=11
pip install -r $REQ
python -m spacy download en_core_web_sm

# Point pyjnius (Pyserini) at the env's Java on every activation
mkdir -p "$CONDA_PREFIX/etc/conda/activate.d"
cat > "$CONDA_PREFIX/etc/conda/activate.d/java.sh" <<'EOS'
export JVM_PATH="$(find "$CONDA_PREFIX" -name libjvm.so | head -1)"
export JAVA_HOME="$(dirname "$(dirname "$(dirname "$JVM_PATH")")")"
EOS
conda deactivate && conda activate $ENV
python -c "from pyserini.search.lucene import LuceneSearcher; print('pyserini OK')"
python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__)"
echo "Environment $ENV ready: conda activate $ENV"
