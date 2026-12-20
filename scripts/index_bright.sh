#!/bin/bash
# Builds the Lucene indexes for the seven BRIGHT StackExchange domains (CPU, a few minutes each).
set -euo pipefail
THREADS=${THREADS:-16}
cd bright
for dataset in biology earth_science economics psychology robotics stackoverflow sustainable_living; do
  python -m pyserini.index.lucene \
    --collection JsonCollection \
    --input data/pyserini_corpus/$dataset \
    --index data/pyserini_indexes/$dataset \
    --generator DefaultLuceneDocumentGenerator \
    --storePositions --storeDocvectors --storeRaw \
    --threads $THREADS
done
