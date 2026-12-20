#!/bin/bash
# Downloads models and data so that runs can work offline. Safe to rerun. Needs internet.
#   bash scripts/download.sh                                   # data + DeepSeek-R1-Distill-Qwen-14B
#   bash scripts/download.sh Qwen/Qwen3-8B Qwen/Qwen3-14B      # more models
set -euo pipefail
source scripts/common.sh
MODELS=("$@")
[ ${#MODELS[@]} -eq 0 ] && MODELS=(deepseek-ai/DeepSeek-R1-Distill-Qwen-14B)
for m in "${MODELS[@]}"; do echo ">> $m"; python -c "import sys; from huggingface_hub import snapshot_download; snapshot_download(sys.argv[1])" "$m"; done

# DL19/DL20 topics and qrels: pyserini 0.22.1 tries an Anserini URL that no longer exists,
# but it checks this cache folder first.
TQ=~/.cache/anserini/topics-and-qrels; mkdir -p $TQ
BASE=https://raw.githubusercontent.com/castorini/anserini-tools/master
for f in topics/topics.dl19-passage.txt topics/topics.dl20.txt qrels/qrels.dl19-passage.txt qrels/qrels.dl20-passage.txt; do
  [ -s $TQ/$(basename $f) ] || curl -fsSL -o $TQ/$(basename $f) $BASE/$f
done
python -c "from pyserini.search.lucene import LuceneSearcher; LuceneSearcher.from_prebuilt_index('msmarco-v1-passage'); print('MS MARCO index OK')"

# BRIGHT corpus, queries and qrels (the scripts write to a relative data/ folder)
if [ ! -f bright/data/pyserini_corpus/biology/biology.jsonl ]; then
  (cd bright && python write_pyserini_qrels.py && python write_pyserini_queries.py && python write_pyserini_corpus.py)
fi
echo "Downloads done. Next: bash scripts/index_bright.sh"
