import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main():

    parser = argparse.ArgumentParser(
        description="Analyse BRIGHT semantic retrieval dynamics"
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0915/retrieval_analysis_bright"
        ),
    )

    parser.add_argument(
        "--experiment-dir",
        type=Path,
        default=Path(
            "bright_Qwen3.6_standard_k5_s0_r0-1-2-3"
        ),
    )

    parser.add_argument(
        "--cutoffs",
        nargs="+",
        type=int,
        choices=[5, 10],
        default=[5, 10],
    )

    args = parser.parse_args()

    BASE = args.base_dir
    EXP = BASE / args.experiment_dir

    DOMAINS = {
        "biology": 103,
        "earth_science": 116,
        "economics": 103,
        "psychology": 101,
        "robotics": 101,
        "stackoverflow": 117,
        "sustainable_living": 108,
    }

    EXPECTED_JUDGMENTS = {
        "biology": 391,
        "earth_science": 588,
        "economics": 800,
        "psychology": 692,
        "robotics": 521,
        "stackoverflow": 569,
        "sustainable_living": 576,
    }

    ROUNDS = [0, 1, 2, 3]
    SEED = 0
    DIMENSION = 2560
    RELEVANCE_THRESHOLD = 1

    cutoffs = sorted(set(args.cutoffs))

    config = json.loads(
        (EXP / "config.json").read_text()
    )

    extraction_config = json.loads(
        (EXP / "embedding_extraction_config.json").read_text()
    )

    if config["dataset"] != "bright":
        raise ValueError("Unexpected dataset")

    if config["model"] != "Qwen3.6":
        raise ValueError("Unexpected retrieval model")

    if config["seed"] != SEED:
        raise ValueError("Unexpected seed")

    if config["rounds"] != ROUNDS:
        raise ValueError("Unexpected retrieval rounds")

    if config["domains"] != DOMAINS:
        raise ValueError("Unexpected domain configuration")

    if config["relevance_threshold"] != RELEVANCE_THRESHOLD:
        raise ValueError("Unexpected relevance threshold")

    if extraction_config["dimension"] != DIMENSION:
        raise ValueError("Unexpected embedding dimension")

    if extraction_config["retrieval_model"] != config["model"]:
        raise ValueError("Retrieval model mismatch")

    if extraction_config["seed"] != SEED:
        raise ValueError("Embedding extraction seed mismatch")

    if extraction_config["missing_documents"] != 0:
        raise ValueError("Missing embeddings")

    if extraction_config["embedding_model"] != (
        "hanhainebula/reason-embed-qwen3-4b-0928"
    ):
        raise ValueError("Unexpected embedding model")

    if extraction_config["revision"] != (
        "3d6370ba43a5f5b805eb8f544e1cf43ce472d702"
    ):
        raise ValueError("Unexpected embedding revision")

    for k in cutoffs:

        save = EXP / f"semantic_similarity_rel1_k{k}"

        if save.exists() and any(save.iterdir()):
            raise FileExistsError(
                f"Output directory is not empty: {save}"
            )

    with np.load(
        EXP / "combined_embeddings.npz",
        allow_pickle=False,
    ) as data:

        domains = data["domains"].astype(str)
        docids = data["docids"].astype(str)
        E = data["embeddings"]

    if domains.ndim != 1 or docids.ndim != 1:
        raise ValueError("Invalid embedding identifiers")

    if len(domains) != len(docids):
        raise ValueError("Embedding identifier count mismatch")

    if E.shape != (11960, DIMENSION):
        raise ValueError(f"Unexpected embedding shape: {E.shape}")

    if len(docids) != len(E):
        raise ValueError("Embedding count mismatch")

    if len(E) != extraction_config["matched_documents"]:
        raise ValueError("Extraction configuration count mismatch")

    if E.dtype != np.float32:
        raise ValueError("Expected float32 embeddings")

    if not np.isfinite(E).all():
        raise ValueError("Nonfinite embeddings")

    keys = list(zip(domains, docids))

    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate embedding keys")

    if set(domains) != set(DOMAINS):
        raise ValueError("Embedding domain mismatch")

    norms = np.linalg.norm(E, axis=1, keepdims=True)

    if not np.isfinite(norms).all() or (norms <= 0).any():
        raise ValueError("Invalid embedding norms")

    if not np.allclose(norms, 1.0, atol=1e-5):
        raise ValueError("Extracted embeddings are not normalized")

    E = E / norms

    idx = {
        key: i
        for i, key in enumerate(keys)
    }

    qrels_path = Path(config["qrels_file"])

    qrels = pd.read_csv(
        qrels_path,
        dtype={
            "domain": str,
            "query_id": str,
            "doc_id": str,
        },
        keep_default_na=False,
    )

    required_qrels_columns = {
        "dataset",
        "domain",
        "query_id",
        "doc_id",
        "relevance",
    }

    if not required_qrels_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels columns")

    if set(qrels["dataset"]) != {"bright"}:
        raise ValueError("Unexpected qrels dataset")

    if len(qrels) != 4137:
        raise ValueError("Unexpected judgment count")

    if not qrels["relevance"].eq(1).all():
        raise ValueError("Expected binary positive judgments")

    if qrels[
        ["domain", "query_id", "doc_id"]
    ].eq("").any().any():
        raise ValueError("Empty qrels identifiers")

    if qrels.duplicated(
        ["domain", "query_id", "doc_id"]
    ).any():
        raise ValueError("Duplicate gold judgments")

    if qrels.groupby("domain").size().to_dict() != (
        EXPECTED_JUDGMENTS
    ):
        raise ValueError("Unexpected domain judgment counts")

    gold = (
        qrels.groupby(["domain", "query_id"])["doc_id"]
        .apply(lambda x: sorted(set(x)))
        .to_dict()
    )

    query_keys = set(gold)

    if len(query_keys) != 749:
        raise ValueError("Unexpected number of queries")

    query_counts = (
        qrels.groupby("domain")["query_id"]
        .nunique()
        .to_dict()
    )

    if query_counts != DOMAINS:
        raise ValueError("Unexpected domain query counts")

    gold_keys = {
        (domain, docid)
        for (domain, qid), documents in gold.items()
        for docid in documents
    }

    if len(gold_keys) != 4105:
        raise ValueError("Unexpected unique gold document count")

    missing_gold = gold_keys - set(idx)

    if missing_gold:
        raise ValueError(
            f"Missing gold embeddings: {len(missing_gold)}"
        )

    print("Dataset: BRIGHT")
    print("Model: Qwen3.6")
    print("Seed:", SEED)
    print("Queries:", len(query_keys))
    print("Gold judgments:", len(qrels))
    print("Unique gold documents:", len(gold_keys))
    print("Embedding shape:", E.shape)

    def sim(domain, a, b):

        a_indices = [
            idx[(domain, docid)]
            for docid in a
        ]

        b_indices = [
            idx[(domain, docid)]
            for docid in b
        ]

        return np.clip(
            E[a_indices] @ E[b_indices].T,
            -1.0,
            1.0,
        )

    def distinct_mean(domain, a, b):

        if not a or not b:
            return np.nan

        similarities = sim(domain, a, b)

        mask = (
            np.asarray(a)[:, None]
            != np.asarray(b)[None, :]
        )

        return (
            float(similarities[mask].mean())
            if mask.any()
            else np.nan
        )

    for K in cutoffs:

        print(f"\nTop-k: {K}", flush=True)

        SAVE = EXP / f"semantic_similarity_rel1_k{K}"

        retrieval_path = EXP / (
            "retrieved_documents.csv"
            if K == 5
            else "retrieved_documents_top10.csv"
        )

        retrieval = pd.read_csv(
            retrieval_path,
            dtype={
                "domain": str,
                "query_id": str,
                "doc_id": str,
                "seed": int,
                "round": int,
                "rank": int,
            },
            keep_default_na=False,
        )

        required_columns = {
            "dataset",
            "domain",
            "model",
            "query_id",
            "doc_id",
            "seed",
            "round",
            "rank",
            "is_gold",
        }

        if not required_columns.issubset(retrieval.columns):
            raise ValueError("Invalid retrieval columns")

        if set(retrieval["dataset"]) != {"bright"}:
            raise ValueError("Unexpected retrieval dataset")

        if set(retrieval["model"]) != {config["model"]}:
            raise ValueError("Unexpected retrieval model")

        if set(retrieval["seed"]) != {SEED}:
            raise ValueError("Unexpected retrieval seed")

        if set(retrieval["round"]) != set(ROUNDS):
            raise ValueError("Unexpected retrieval rounds")

        if retrieval[
            ["domain", "query_id", "doc_id"]
        ].eq("").any().any():
            raise ValueError("Empty retrieval identifiers")

        if retrieval.duplicated(
            ["domain", "query_id", "seed", "round", "rank"]
        ).any():
            raise ValueError("Duplicate retrieval ranks")

        if retrieval.duplicated(
            ["domain", "query_id", "seed", "round", "doc_id"]
        ).any():
            raise ValueError("Duplicate retrieved documents")

        expected_lists = len(query_keys) * len(ROUNDS)

        if len(retrieval) != expected_lists * K:
            raise ValueError("Unexpected retrieval occurrence count")

        list_counts = retrieval.groupby(
            ["domain", "query_id", "seed", "round"]
        ).size()

        expected_combinations = {
            (domain, qid, SEED, r)
            for domain, qid in query_keys
            for r in ROUNDS
        }

        if set(list_counts.index) != expected_combinations:
            raise ValueError("Incomplete retrieval grid")

        if not list_counts.eq(K).all():
            raise ValueError("Incomplete retrieval lists")

        retrieved_keys = set(
            zip(retrieval["domain"], retrieval["doc_id"])
        )

        missing = (retrieved_keys | gold_keys) - set(idx)

        if missing:
            raise ValueError(
                f"Missing embeddings: {len(missing)}"
            )

        expected_unique = 5385 if K == 5 else 9446

        if len(retrieved_keys) != expected_unique:
            raise ValueError(
                "Unexpected unique retrieved document count"
            )

        precision_column = f"precision_at_{K}"
        recall_column = f"gold_recall_at_{K}"

        rows = []

        for (domain, qid, seed), group in retrieval.groupby(
            ["domain", "query_id", "seed"],
            sort=True,
        ):

            seen = set()
            prev = None

            g = gold[(domain, qid)]
            gold_set = set(g)

            for r, df in group.groupby("round", sort=True):

                df = df.sort_values("rank")

                docs = df["doc_id"].tolist()
                doc_set = set(docs)

                if len(docs) != K or len(doc_set) != K:
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: invalid list"
                    )

                if df["rank"].tolist() != list(range(1, K + 1)):
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: invalid ranks"
                    )

                s = sim(domain, docs, docs)

                within = float(
                    s[np.triu_indices(K, 1)].mean()
                )

                if prev is not None:

                    cross = float(
                        sim(domain, docs, prev).mean()
                    )

                    cross_distinct = distinct_mean(
                        domain, docs, prev
                    )

                    intersection = len(
                        doc_set & set(prev)
                    )

                    overlap = intersection / K

                    jaccard = (
                        intersection
                        / len(doc_set | set(prev))
                    )

                else:

                    cross = np.nan
                    cross_distinct = np.nan
                    overlap = np.nan
                    jaccard = np.nan

                gold_similarity = distinct_mean(
                    domain, docs, g
                )

                new = sorted(doc_set - seen)

                if new and seen:

                    historical_similarity = sim(
                        domain,
                        new,
                        sorted(seen),
                    )

                    novelty = float(
                        (
                            1
                            - historical_similarity.max(axis=1)
                        ).mean()
                    )

                else:

                    novelty = np.nan

                if r == 0:

                    novelty_zero_filled = 0.0

                elif not new:

                    novelty_zero_filled = 0.0

                else:

                    novelty_zero_filled = novelty

                hits = len(doc_set & gold_set)

                expected_flags = [
                    int(docid in gold_set)
                    for docid in docs
                ]

                if df["is_gold"].tolist() != expected_flags:
                    raise ValueError(
                        f"{domain} Q{qid} R{r}: "
                        "gold indicator mismatch"
                    )

                precision = hits / K

                recall = (
                    hits / len(gold_set)
                    if gold_set
                    else np.nan
                )

                rows.append({
                    "domain": domain,
                    "query_id": qid,
                    "seed": seed,
                    "round": r,
                    "within_similarity": within,
                    "cross_similarity": cross,
                    "cross_distinct_ids": cross_distinct,
                    "gold_similarity": gold_similarity,
                    "overlap": overlap,
                    "jaccard": jaccard,
                    "semantic_novelty": novelty,
                    "semantic_novelty_zero_filled": (
                        novelty_zero_filled
                    ),
                    "new_documents": len(new),
                    "gold_hits": hits,
                    precision_column: precision,
                    recall_column: recall,
                })

                seen.update(docs)
                prev = docs

        results = pd.DataFrame(rows)

        if len(results) != expected_lists:
            raise ValueError("Unexpected metric observation count")

        if results.duplicated(
            ["domain", "query_id", "seed", "round"]
        ).any():
            raise ValueError("Duplicate metric observations")

        baseline = results[results["round"] == 0]

        undefined_baseline = [
            "cross_similarity",
            "cross_distinct_ids",
            "overlap",
            "jaccard",
            "semantic_novelty",
        ]

        if not baseline[
            undefined_baseline
        ].isna().all().all():
            raise ValueError("Invalid baseline metrics")

        if not baseline["new_documents"].eq(K).all():
            raise ValueError("Invalid baseline document count")

        no_new = results[
            (results["round"] > 0)
            & (results["new_documents"] == 0)
        ]

        if not no_new["semantic_novelty"].isna().all():
            raise ValueError("Invalid conditional novelty")

        if not no_new[
            "semantic_novelty_zero_filled"
        ].eq(0).all():
            raise ValueError("Invalid zero-filled novelty")

        with_new = results[
            (results["round"] > 0)
            & (results["new_documents"] > 0)
        ]

        if with_new["semantic_novelty"].isna().any():
            raise ValueError("Missing novelty for new documents")

        bounded_metrics = [
            "overlap",
            "jaccard",
            precision_column,
            recall_column,
        ]

        for column in bounded_metrics:

            values = results[column].dropna()

            if not values.between(0, 1).all():
                raise ValueError(
                    f"Out-of-range metric: {column}"
                )

        metric_columns = [
            column
            for column in results.columns
            if column not in [
                "domain",
                "query_id",
                "seed",
                "round",
            ]
        ]

        query_means = (
            results.groupby(
                ["domain", "query_id", "round"]
            )[metric_columns]
            .mean()
            .reset_index()
        )

        if len(query_means) != expected_lists:
            raise ValueError(
                "Unexpected query-level observation count"
            )

        domain_summary = (
            query_means.groupby(
                ["domain", "round"]
            )[metric_columns]
            .mean()
        )

        domain_std = (
            query_means.groupby(
                ["domain", "round"]
            )[metric_columns]
            .std()
        )

        domain_valid = (
            query_means.groupby(
                ["domain", "round"]
            )[metric_columns]
            .count()
        )

        pooled_summary = (
            query_means.groupby("round")[metric_columns]
            .mean()
        )

        pooled_std = (
            query_means.groupby("round")[metric_columns]
            .std()
        )

        pooled_valid = (
            query_means.groupby("round")[metric_columns]
            .count()
        )

        macro_summary = (
            domain_summary.groupby("round")[metric_columns]
            .mean()
        )

        macro_valid_domains = (
            domain_summary.groupby("round")[metric_columns]
            .count()
        )

        if len(domain_summary) != 28:
            raise ValueError("Incomplete domain summaries")

        def diagnostics(group_columns):

            table = (
                results.groupby(group_columns)
                .agg(
                    retrieval_lists=("query_id", "size"),
                    valid_novelty_observations=(
                        "semantic_novelty", "count"
                    ),
                    lists_with_new_documents=(
                        "new_documents",
                        lambda x: int(x.gt(0).sum()),
                    ),
                    lists_without_new_documents=(
                        "new_documents",
                        lambda x: int(x.eq(0).sum()),
                    ),
                )
            )

            table["no_new_documents_percent"] = (
                100
                * table["lists_without_new_documents"]
                / table["retrieval_lists"]
            )

            table["valid_novelty_percent"] = (
                100
                * table["valid_novelty_observations"]
                / table["retrieval_lists"]
            )

            return table

        domain_diagnostics = diagnostics(
            ["domain", "round"]
        )

        pooled_diagnostics = diagnostics(["round"])

        macro_diagnostics = (
            domain_diagnostics[
                [
                    "no_new_documents_percent",
                    "valid_novelty_percent",
                ]
            ]
            .groupby("round")
            .mean()
        )

        SAVE.mkdir(parents=True, exist_ok=True)

        results.to_csv(
            SAVE / "semantic_similarity_per_seed.csv",
            index=False,
        )

        query_means.to_csv(
            SAVE / "semantic_similarity_per_query.csv",
            index=False,
        )

        domain_summary.to_csv(
            SAVE / "semantic_similarity_domain_summary.csv"
        )

        domain_std.to_csv(
            SAVE / "semantic_similarity_domain_std.csv"
        )

        domain_valid.to_csv(
            SAVE / "valid_observations_per_domain.csv"
        )

        pooled_summary.to_csv(
            SAVE / "semantic_similarity_pooled_summary.csv"
        )

        pooled_std.to_csv(
            SAVE / "semantic_similarity_pooled_std.csv"
        )

        pooled_valid.to_csv(
            SAVE / "valid_observations_pooled.csv"
        )

        macro_summary.to_csv(
            SAVE / "semantic_similarity_macro_summary.csv"
        )

        macro_valid_domains.to_csv(
            SAVE / "valid_domains_macro.csv"
        )

        domain_diagnostics.to_csv(
            SAVE / "semantic_similarity_domain_diagnostics.csv"
        )

        pooled_diagnostics.to_csv(
            SAVE / "semantic_similarity_pooled_diagnostics.csv"
        )

        macro_diagnostics.to_csv(
            SAVE / "semantic_similarity_macro_diagnostics.csv"
        )

        analysis_config = {
            "dataset": "bright",
            "model": config["model"],
            "seed": SEED,
            "rounds": ROUNDS,
            "k": K,
            "domains": DOMAINS,
            "relevance_threshold": RELEVANCE_THRESHOLD,
            "embedding_model": (
                extraction_config["embedding_model"]
            ),
            "embedding_revision": (
                extraction_config["revision"]
            ),
            "embedding_dimension": DIMENSION,
            "similarity_measure": "cosine",
            "embedding_normalization": "L2",
            "document_identity": ["domain", "doc_id"],
            "query_identity": ["domain", "query_id"],
            "ranking_order": "recorded_trec_rank",
            "retrieval_path": str(retrieval_path),
            "qrels_path": str(qrels_path),
            "embeddings_path": str(
                EXP / "combined_embeddings.npz"
            ),
            "aggregation": {
                "query": "mean_across_seeds",
                "domain": "mean_across_queries_within_domain",
                "pooled": "mean_across_all_queries",
                "macro": "equal_weight_mean_across_valid_domains",
                "standard_deviation": "sample_std_across_queries",
                "missing_values": "excluded",
            },
            "metric_definitions": {
                "within_similarity": (
                    "Mean cosine across unique unordered pairs "
                    "within current retrieval list"
                ),
                "cross_similarity": (
                    "Mean cosine across all current and "
                    "previous retrieval document pairs"
                ),
                "cross_distinct_ids": (
                    "Cross-round mean cosine excluding "
                    "identical document IDs"
                ),
                "gold_similarity": (
                    "Mean cosine between retrieved and gold "
                    "documents excluding identical IDs"
                ),
                "overlap": (
                    "Intersection size divided by k"
                ),
                "jaccard": (
                    "Intersection size divided by union size"
                ),
                "semantic_novelty": (
                    "Mean of one minus maximum historical cosine "
                    "for newly retrieved documents; undefined "
                    "at baseline or when no new documents exist"
                ),
                "semantic_novelty_zero_filled": (
                    "Same novelty definition, with zero at "
                    "baseline and when no new documents exist"
                ),
                "new_documents": (
                    "Documents absent from all earlier top-k lists"
                ),
                "gold_hits": (
                    "Number of relevant retrieved documents"
                ),
                precision_column: "Gold hits divided by k",
                recall_column: (
                    "Gold hits divided by total known gold documents"
                ),
            },
            "summary": {
                "queries": len(query_keys),
                "judgments": len(qrels),
                "unique_gold_documents": len(gold_keys),
                "unique_retrieved_documents": len(retrieved_keys),
                "retrieval_lists": len(results),
                "document_occurrences": len(retrieval),
                "missing_embeddings": 0,
            },
        }

        with (SAVE / "config.json").open("x") as f:
            json.dump(analysis_config, f, indent=2)

        print("Observations:", len(results))
        print("Unique retrieved documents:", len(retrieved_keys))

        print("\nMacro mean per round")
        print(macro_summary.round(4).T.to_string())

        print("\nPooled mean per round")
        print(pooled_summary.round(4).T.to_string())

        print("\nPooled diagnostics")
        print(pooled_diagnostics.round(2).to_string())

        print(f"\nSaved: {SAVE}")

    print("\nAll semantic similarity checks passed")


if __name__ == "__main__":
    main()
