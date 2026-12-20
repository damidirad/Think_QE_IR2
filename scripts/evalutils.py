"""Shared helpers for the analysis scripts: run/qrels readers, nDCG@10 and the paired sign-flip test."""
import math
import os
import random
from collections import defaultdict

BRIGHT = ["biology", "earth_science", "economics", "psychology", "robotics", "stackoverflow",
          "sustainable_living"]
DL = {"dl19": "dl19-passage", "dl20": "dl20-passage"}


def read_run(path):
    ranked = defaultdict(list)
    with open(path) as f:
        for line in f:
            qid, _, docid, rank, score, *_ = line.split()
            ranked[qid].append((int(rank), docid, float(score)))
    return {q: [(d, s) for _, d, s in sorted(v)] for q, v in ranked.items()}


def read_qrels(dataset, bright_dir):
    rel = defaultdict(dict)
    if dataset in DL:
        # Local copy first: get_qrels() may try to download, which hangs on offline machines.
        local = os.path.expanduser(f"~/.cache/anserini/topics-and-qrels/qrels.{DL[dataset]}.txt")
        if os.path.exists(local):
            with open(local) as f:
                for line in f:
                    q, _, d, r = line.split()
                    rel[q][d] = int(r)
        else:
            print(f"  (no local qrels at {local}; using pyserini get_qrels, needs network)", flush=True)
            from pyserini.search import get_qrels
            for q, docs in get_qrels(DL[dataset]).items():
                for d, r in docs.items():
                    rel[str(q)][str(d)] = int(r)
    else:
        with open(os.path.join(bright_dir, "pyserini_qrels", f"{dataset}.tsv")) as f:
            for line in f:
                q, _, d, r = line.split()
                rel[q][d] = int(r)
    return rel


def ndcg10(docids, qrel):
    """trec_eval ndcg_cut.10 conventions: gain = label, log2(rank+1) discount."""
    dcg = sum(qrel.get(d, 0) / math.log2(i + 2) for i, d in enumerate(docids[:10]))
    ideal = sorted((g for g in qrel.values() if g > 0), reverse=True)[:10]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg > 0 else 0.0


def sign_flip_p(diffs, n_perm=20000, seed=0):
    import random
    rnd = random.Random(seed)
    obs = abs(sum(diffs))
    hits = sum(abs(sum(d if rnd.random() < 0.5 else -d for d in diffs)) >= obs - 1e-12
               for _ in range(n_perm))
    return (hits + 1) / (n_perm + 1)
