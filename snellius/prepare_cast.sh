#!/bin/bash
# CoverageBench CAsT 2020 (25 topics, ~6 nuggets each): topics, nugget qrels, nuggets and the paper's runs into
# coveragebench/data/ (same layout as snellius/prepare_crux.sh), plus Pyserini's prebuilt BM25 index `cast2019`
# (TREC CAsT v1 collection: MS MARCO passages + TREC CAR paragraphs, 38.4M; 21 GB) into $WORK/indexes/cast2019.
# Login node, from the repo root:  bash snellius/prepare_cast.sh
#   labels  hltcoe/coveragebench (Apache-2.0; arXiv 2603.20034). Nuggets = the retained CAsT turns: manually rewritten
#           utterance + canonical result passage; nugget ids are "<topic>_<turn>".
set -euo pipefail
source snellius/common.sh
D=coveragebench/data
CB=https://huggingface.co/datasets/hltcoe/coveragebench/resolve/main
mkdir -p $D/pyserini_queries $D/pyserini_qrels $D/nugget_qrels $D/nuggets $D/paper_runs
curl -sfL -o $D/pyserini_queries/cast2020.tsv $CB/topics/cast2020_topics.tsv      # "qid<TAB>topic description"
curl -sfL -o $D/nugget_qrels/cast2020.qrels   $CB/qrels/cast.qrels               # "qid nugget docid 1"
curl -sfL -o $D/nuggets/cast2020.json         $CB/nuggets/cast_topic_nuggets.json
awk '$4>0 {print $1"\t0\t"$3"\t1"}' $D/nugget_qrels/cast2020.qrels | sort -u > $D/pyserini_qrels/cast2020.tsv
# the paper's runs ({qid: {docid: score}} JSON) -> TREC run files (BM25 / Qwen3-8B depth 100; rerankers on top 50)
for r in Initial-Retrieval/initial_bm25 Initial-Retrieval/initial_qwen3 Rank1-Reranking/rank1_bm25 \
         Rank1-Reranking/rank1_qwen3 Qwen3-Reranker/rerank_bm25_qwen3 Qwen3-Reranker/rerank_qwen3_qwen3; do
  curl -sfL $CB/ranking/CAST/$r.json | python -c "
import json, sys
for qid, hits in json.load(sys.stdin).items():
    for rank, (docid, score) in enumerate(sorted(hits.items(), key=lambda x: -x[1]), 1):
        print(f'{qid} Q0 {docid} {rank} {score:.6f} $(basename $r)')" > $D/paper_runs/cast2020.$(basename $r).run
done
# Pyserini's prebuilt BM25 index `cast2019`, unpacked into its own folder $WORK/indexes/cast2019 (not via
# from_prebuilt_index: a second process re-verifying the shared pyserini cache once emptied the unpacked index)
IDX=$WORK/indexes/cast2019
if [ ! -f $IDX/segments.gen ] && ! ls $IDX/segments_* >/dev/null 2>&1; then
  mkdir -p $WORK/indexes/cast2019_dl && cd $WORK/indexes/cast2019_dl
  curl -sfL --retry 5 -o index-cast2019.tar.gz https://rgw.cs.uwaterloo.ca/pyserini/indexes/index-cast2019.tar.gz
  [ "$(md5sum index-cast2019.tar.gz | cut -d' ' -f1)" = 36e604d7f5a4e08ade54e446be2f6345 ] || { echo "md5 mismatch"; exit 1; }
  tar -xzf index-cast2019.tar.gz && mv index-cast2019 $IDX && rm index-cast2019.tar.gz && cd - >/dev/null
fi
python -c "from pyserini.search.lucene import LuceneSearcher; print('cast2019 docs:', LuceneSearcher('$IDX').num_docs)"
wc -l $D/pyserini_queries/cast2020.tsv $D/nugget_qrels/cast2020.qrels $D/pyserini_qrels/cast2020.tsv $D/paper_runs/cast2020.*.run
