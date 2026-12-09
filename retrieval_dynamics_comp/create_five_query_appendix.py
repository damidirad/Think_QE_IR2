
import argparse
import json
import re
from pathlib import Path


def get_final_answer(value):
    """Remove explicit thinking blocks and retain the final answer."""

    if isinstance(value, dict):

        for key in ["final", "answer", "response", "text"]:

            if key in value:
                return get_final_answer(value[key])

        return json.dumps(value, ensure_ascii=False)

    text = str(value)

    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL
    )

    if "</think>" in text:
        text = text.rsplit("</think>", 1)[-1]

    if "<think>" in text:
        text = text.split("<think>", 1)[0]

    return text.strip()


def dcg(grades, gain="linear"):

    import numpy as np

    grades = np.asarray(grades, dtype=float)

    discounts = np.log2(
        np.arange(2, len(grades) + 2)
    )

    if gain == "exponential":
        gains = 2**grades - 1
    else:
        gains = grades

    return np.sum(gains / discounts)


def ndcg_at_k(ranked_ids, judgments, k, gain="linear"):

    observed = [
        judgments.get(docid, 0)
        for docid in ranked_ids[:k]
    ]

    observed += [0] * (k - len(observed))

    ideal = sorted(
        judgments.values(),
        reverse=True
    )[:k]

    ideal += [0] * (k - len(ideal))

    denominator = dcg(ideal, gain)

    return (
        float(dcg(observed, gain) / denominator)
        if denominator else 0.0
    )


def main():

    # Command-line arguments
    parser = argparse.ArgumentParser(
        description="Generate ThinkQE query-level case studies."
    )

    parser.add_argument(
        "--dataset",
        required=True,
        choices=["dl19", "dl20"]
    )

    parser.add_argument("--model", required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ablation", type=str, default=None)

    parser.add_argument(
        "--rounds",
        nargs="+",
        type=int,
        default=[0, 1, 2, 3]
    )

    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--num-queries", type=int, default=5)

    parser.add_argument(
        "--query-ids",
        nargs="+",
        default=None
    )

    parser.add_argument(
        "--relevance-threshold",
        type=int,
        choices=[1, 2, 3],
        default=2
    )

    parser.add_argument(
        "--ndcg-gain",
        choices=["linear", "exponential"],
        default="linear"
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("/scratch-shared/scur0915/retrieval_analysis")
    )

    parser.add_argument(
        "--ground-truth-dir",
        type=Path,
        default=None
    )

    parser.add_argument(
        "--runs-dir",
        type=Path,
        default=None
    )

    parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()

    import numpy as np
    import pandas as pd

    # Configuration
    BASE = args.base_dir

    GROUND_TRUTH_DIR = (
        args.ground_truth_dir
        if args.ground_truth_dir is not None
        else BASE
    )

    DATASET = args.dataset
    MODEL = args.model
    SEED = args.seed
    ROUNDS = sorted(args.rounds)
    ABLATION = args.ablation

    K = args.k
    NUM_QUERIES = args.num_queries
    RELEVANCE_THRESHOLD = args.relevance_threshold
    NDCG_GAIN = args.ndcg_gain

    FIRST_ROUND = ROUNDS[0]
    FINAL_ROUND = ROUNDS[-1]

    EXPECTED_QUERIES = {
        "dl19": 43,
        "dl20": 54
    }

    EXPECTED_JUDGMENTS = {
        "dl19": 9260,
        "dl20": 11386
    }

    # Validate arguments
    if SEED < 0:
        parser.error("--seed must be non-negative")

    if K <= 0:
        parser.error("--k must be positive")

    if NUM_QUERIES <= 0:
        parser.error("--num-queries must be positive")

    if NUM_QUERIES > EXPECTED_QUERIES[DATASET]:
        parser.error("--num-queries exceeds the judged query count")

    if len(ROUNDS) != len(set(ROUNDS)):
        parser.error("--rounds must contain unique integers")

    if len(ROUNDS) < 2:
        parser.error("At least two retrieval rounds are required")

    if FIRST_ROUND != 0:
        parser.error("--rounds must include baseline round 0")

    if ROUNDS != list(range(FINAL_ROUND + 1)):
        parser.error("--rounds must be consecutive, starting from 0")

    if not MODEL or "/" in MODEL or "\\" in MODEL:
        parser.error("--model must be a valid directory tag")

    if ABLATION is not None:

        if not ABLATION or "/" in ABLATION or "\\" in ABLATION:
            parser.error("--ablation must be a valid directory tag")

        if ABLATION == "standard":
            parser.error("Omit --ablation for standard experiments")

    if args.query_ids is not None:

        if len(args.query_ids) != len(set(args.query_ids)):
            parser.error("--query-ids must contain unique IDs")

        if len(args.query_ids) > NUM_QUERIES:
            parser.error("--query-ids exceeds --num-queries")

    # Select source directory
    if args.runs_dir is not None:
        SHARED = args.runs_dir

    elif MODEL == "Qwen3.6":
        SHARED = Path("/scratch-shared/scur0920/thinkqe/outputs")

    elif MODEL == "Qwen3.8-27B":
        SHARED = Path("/scratch-shared/scur0900/thinkqe/outputs")

    else:
        parser.error("Unknown model location. Specify --runs-dir.")

    # Experiment paths
    CONDITION = ABLATION if ABLATION else "standard"
    ABLATION_TAG = f"{ABLATION}_" if ABLATION else ""
    ROUND_TAG = "-".join(map(str, ROUNDS))

    RUN = SHARED / (
        f"{DATASET}_{MODEL}__{ABLATION_TAG}batched_s{SEED}"
    )

    EXPERIMENT = BASE / (
        f"{DATASET}_{MODEL}_{CONDITION}"
        f"_k{K}_s{SEED}_r{ROUND_TAG}"
    )

    OUT = EXPERIMENT / (
        f"case_studies_n{NUM_QUERIES}"
        f"_rel{RELEVANCE_THRESHOLD}"
        f"_{NDCG_GAIN}"
    )

    QRELS_PATH = GROUND_TRUTH_DIR / "ground_truth_qrels.csv"

    if not RUN.is_dir():
        raise FileNotFoundError(f"Run directory not found: {RUN}")

    if not QRELS_PATH.is_file():
        raise FileNotFoundError(f"Qrels not found: {QRELS_PATH}")

    if OUT.exists() and any(OUT.iterdir()) and not args.overwrite:
        raise FileExistsError(
            f"Output directory already contains files: {OUT}\n"
            "Use --overwrite to replace case studies."
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seed:", SEED)
    print("Rounds:", ROUNDS)
    print("Top-k:", K)
    print("Number of case studies:", NUM_QUERIES)
    print("Relevance threshold:", RELEVANCE_THRESHOLD)
    print("nDCG gain:", NDCG_GAIN)
    print("Source:", RUN)
    print("Ground truth:", QRELS_PATH)
    print("Output:", OUT)

    # Load ground-truth judgments
    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={"query_id": str, "doc_id": str}
    )

    required_columns = {
        "query_id", "doc_id", "relevance", "dataset"
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError("Invalid qrels CSV columns")

    qrels = qrels[qrels.dataset == DATASET].copy()

    if qrels[["query_id", "doc_id"]].isna().any().any():
        raise ValueError("Missing query or document IDs")

    if qrels.duplicated(["query_id", "doc_id"]).any():
        raise ValueError("Duplicate ground-truth judgments")

    if not qrels.relevance.isin([0, 1, 2, 3]).all():
        raise ValueError("Invalid relevance grades")

    if len(qrels) != EXPECTED_JUDGMENTS[DATASET]:
        raise ValueError(
            f"Unexpected judgment count: {len(qrels)}"
        )

    judgments = {
        str(qid): dict(zip(group.doc_id, group.relevance))
        for qid, group in qrels.groupby("query_id")
    }

    query_ids = set(judgments)

    if len(query_ids) != EXPECTED_QUERIES[DATASET]:
        raise ValueError(
            f"Expected {EXPECTED_QUERIES[DATASET]} judged queries, "
            f"found {len(query_ids)}"
        )

    print("\nJudged queries:", len(query_ids))

    # Load original queries
    topics_path = (
        RUN / "bm25-aug0_result_retrieval.trec.topics.jsonl"
    )

    if not topics_path.is_file():
        raise FileNotFoundError(
            f"Topics file not found: {topics_path}"
        )

    topics = {}

    with topics_path.open(encoding="utf-8") as f:

        for line in f:

            if not line.strip():
                continue

            record = json.loads(line)

            if not isinstance(record, list) or len(record) < 2:
                raise ValueError(
                    f"Unexpected topic format: {record}"
                )

            qid = str(record[0])
            query = str(record[1])

            if qid in topics:
                raise ValueError(f"Duplicate topic: {qid}")

            topics[qid] = query

    missing_topics = query_ids - set(topics)

    if missing_topics:
        raise ValueError(
            f"Missing topics: {sorted(missing_topics)}"
        )

    # Load retrieval rankings
    rankings = {}

    required_depth = max(K, 10)

    for r in ROUNDS:

        path = RUN / f"bm25-aug{r}_result_retrieval.trec"

        if not path.is_file():
            raise FileNotFoundError(
                f"Retrieval file not found: {path}"
            )

        df = pd.read_csv(
            path,
            sep=r"\s+",
            names=[
                "qid", "Q0", "docid",
                "rank", "score", "tag"
            ],
            dtype={
                "qid": str,
                "docid": str,
                "rank": int
            }
        )

        df = df[df.qid.isin(query_ids)].copy()

        if df["docid"].isna().any():
            raise ValueError(
                f"Round {r}: missing document IDs"
            )

        if df.duplicated(["qid", "rank"]).any():
            raise ValueError(
                f"Round {r}: duplicate ranks"
            )

        if df.duplicated(["qid", "docid"]).any():
            raise ValueError(
                f"Round {r}: duplicate documents"
            )

        df = df.sort_values(["qid", "rank"])

        missing_queries = query_ids - set(df.qid)

        if missing_queries:
            raise ValueError(
                f"Round {r}: missing queries "
                f"{sorted(missing_queries)}"
            )

        for qid, group in df.groupby("qid"):

            if len(group) < required_depth:
                raise ValueError(
                    f"Query {qid}, round {r}: "
                    f"fewer than {required_depth} documents"
                )

            observed_ranks = group["rank"].tolist()

            expected_ranks = list(
                range(1, len(group) + 1)
            )

            if observed_ranks != expected_ranks:
                raise ValueError(
                    f"Query {qid}, round {r}: "
                    "invalid ranking positions"
                )

            rankings[(qid, r)] = group.docid.tolist()

        print(
            f"Round {r} | "
            f"Queries: {df.qid.nunique()} | "
            f"Documents: {len(df)}"
        )

    # Load generated responses
    responses = {}

    GENERATION_ROUNDS = [
        r for r in ROUNDS if r > 0
    ]

    for r in GENERATION_ROUNDS:

        path = (
            RUN /
            f"bm25-aug{r}_result_retrieval.trec.responses.json"
        )

        if not path.is_file():
            raise FileNotFoundError(
                f"Responses file not found: {path}"
            )

        with path.open(encoding="utf-8") as f:
            raw = json.load(f)

        if not isinstance(raw, dict):
            raise ValueError(
                f"Unexpected response format in {path}"
            )

        for qid, values in raw.items():

            qid = str(qid)

            if qid not in query_ids:
                continue

            if not isinstance(values, list):
                values = [values]

            responses[(qid, r)] = [
                get_final_answer(value)
                for value in values
            ]

        missing_responses = {
            qid for qid in query_ids
            if (qid, r) not in responses
            or not any(responses[(qid, r)])
        }

        if missing_responses:
            raise ValueError(
                f"Round {r}: missing or empty responses "
                f"for {sorted(missing_responses)}"
            )

    # Calculate query-level metrics
    rows = []

    relevant_column = f"relevant_at_{K}"
    overlap_column = f"top{K}_overlap"
    new_relevant_column = f"new_relevant_at_{K}"
    cumulative_new_column = f"first_seen_relevant_at_{K}"

    for qid in sorted(query_ids):

        previous_topk = None
        seen_documents = set()

        grades = judgments[qid]

        for r in ROUNDS:

            docs = rankings[(qid, r)]
            topk = docs[:K]

            relevant = {
                doc for doc in topk
                if grades.get(doc, 0) >= RELEVANCE_THRESHOLD
            }

            first_seen_relevant = len(
                relevant - seen_documents
            )

            if previous_topk is None:

                overlap = np.nan
                new_relevant = np.nan

            else:

                overlap = len(
                    set(topk) & set(previous_topk)
                )

                new_relevant = len(
                    relevant - set(previous_topk)
                )

            rows.append({
                "query_id": qid,
                "round": r,
                relevant_column: len(relevant),
                "ndcg_at_5": ndcg_at_k(
                    docs, grades, 5, NDCG_GAIN
                ),
                "ndcg_at_10": ndcg_at_k(
                    docs, grades, 10, NDCG_GAIN
                ),
                overlap_column: overlap,
                new_relevant_column: new_relevant,
                cumulative_new_column: first_seen_relevant
            })

            seen_documents.update(topk)
            previous_topk = topk

    metrics = pd.DataFrame(rows)

    expected_rows = len(query_ids) * len(ROUNDS)

    if len(metrics) != expected_rows:
        raise ValueError(
            f"Expected {expected_rows} metric rows, "
            f"found {len(metrics)}"
        )

    # Select representative queries
    pivot = metrics.pivot(
        index="query_id",
        columns="round",
        values="ndcg_at_10"
    )

    delta = pivot[FINAL_ROUND] - pivot[FIRST_ROUND]

    selected = []
    selection_reasons = {}

    def add_query(qid, reason):

        if qid not in selected and len(selected) < NUM_QUERIES:

            selected.append(qid)
            selection_reasons[qid] = reason

    # Include manually specified queries
    if args.query_ids is not None:

        for qid in args.query_ids:

            if qid not in query_ids:
                raise ValueError(
                    f"Requested query is not judged: {qid}"
                )

            add_query(qid, "manually_selected")

    # Largest improvement
    positive_delta = delta[delta > 0]

    if not positive_delta.empty:

        add_query(
            positive_delta.idxmax(),
            "largest_improvement"
        )

    # Largest deterioration
    negative_delta = delta[delta < 0]

    if not negative_delta.empty:

        add_query(
            negative_delta.idxmin(),
            "largest_deterioration"
        )

    # Query closest to median performance change
    median_distance = (
        delta - delta.median()
    ).abs()

    for qid in median_distance.sort_values().index:

        if qid not in selected:

            add_query(qid, "median_change")
            break

    # Early improvement followed by deterioration
    if len(ROUNDS) >= 3:

        early_round = ROUNDS[1]

        early_gain = (
            pivot[early_round] - pivot[FIRST_ROUND]
        )

        late_change = (
            pivot[FINAL_ROUND] - pivot[early_round]
        )

        eligible = (
            (early_gain > 0) &
            (late_change < 0)
        )

        early_then_decline = (
            early_gain - late_change
        )[eligible]

        for qid in early_then_decline.sort_values(
            ascending=False
        ).index:

            if qid not in selected:

                add_query(
                    qid,
                    "early_improvement_then_decline"
                )

                break

    # Fill remaining positions by absolute performance change
    for qid in delta.abs().sort_values(
        ascending=False
    ).index:

        if len(selected) >= NUM_QUERIES:
            break

        add_query(
            qid,
            "large_absolute_change"
        )

    if len(selected) != NUM_QUERIES:
        raise ValueError(
            f"Expected {NUM_QUERIES} selected queries, "
            f"found {len(selected)}"
        )

    # Prepare case-study export
    export = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seed": SEED,
        "rounds": ROUNDS,
        "k": K,
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "ndcg_gain": NDCG_GAIN,
        "selected_queries": selected,
        "selection_reasons": selection_reasons,
        "queries": {}
    }

    retrieved_rows = []

    for qid in selected:

        subset = (
            metrics[metrics.query_id == qid]
            .set_index("round")
        )

        query_data = {
            "original_query": topics[qid],
            "selection_reason": selection_reasons[qid],
            "delta_ndcg_at_10": round(
                float(delta[qid]), 6
            ),
            "rounds": {}
        }

        for r in ROUNDS:

            docs = rankings[(qid, r)]
            grades = judgments[qid]

            topk = []

            for rank, docid in enumerate(
                docs[:K],
                start=1
            ):

                grade = grades.get(docid)

                passage = {
                    "rank": rank,
                    "doc_id": docid,
                    "relevance": (
                        int(grade)
                        if grade is not None
                        else None
                    ),
                    "is_judged": grade is not None,
                    "is_relevant": (
                        bool(grade >= RELEVANCE_THRESHOLD)
                        if grade is not None
                        else False
                    )
                }

                topk.append(passage)

                retrieved_rows.append({
                    "query_id": qid,
                    "round": r,
                    **passage
                })

            row = subset.loc[r]

            round_data = {
                "stage": "BM25" if r == 0 else f"R{r}",
                "metrics": {
                    relevant_column: int(
                        row[relevant_column]
                    ),
                    "ndcg_at_5": round(
                        float(row["ndcg_at_5"]), 6
                    ),
                    "ndcg_at_10": round(
                        float(row["ndcg_at_10"]), 6
                    ),
                    overlap_column: (
                        int(row[overlap_column])
                        if pd.notna(row[overlap_column])
                        else None
                    ),
                    new_relevant_column: (
                        int(row[new_relevant_column])
                        if pd.notna(row[new_relevant_column])
                        else None
                    ),
                    cumulative_new_column: int(
                        row[cumulative_new_column]
                    )
                },
                f"top{K}_passages": topk,
                "generated_responses": (
                    responses[(qid, r)]
                    if r > 0 else []
                )
            }

            query_data["rounds"][str(r)] = round_data

        export["queries"][qid] = query_data

    # Prepare generated-response export
    selected_responses = {
        qid: {
            "original_query": topics[qid],
            "selection_reason": selection_reasons[qid],
            "rounds": {
                str(r): responses[(qid, r)]
                for r in GENERATION_ROUNDS
            }
        }
        for qid in selected
    }

    # Prepare selected-query summary
    summary = (
        metrics[metrics.query_id.isin(selected)]
        .pivot(
            index="query_id",
            columns="round",
            values="ndcg_at_10"
        )
        .reindex(selected)
    )

    summary.columns = [
        "BM25" if r == 0 else f"R{r}"
        for r in ROUNDS
    ]

    summary["Delta"] = delta.reindex(selected)

    summary["selection_reason"] = [
        selection_reasons[qid]
        for qid in selected
    ]

    # Save results
    OUT.mkdir(parents=True, exist_ok=True)

    metrics.to_csv(
        OUT / "all_query_metrics.csv",
        index=False
    )

    selected_metrics = metrics[
        metrics.query_id.isin(selected)
    ].copy()

    selected_metrics["selection_reason"] = (
        selected_metrics.query_id.map(selection_reasons)
    )

    selected_metrics.to_csv(
        OUT / "selected_query_metrics.csv",
        index=False
    )

    pd.DataFrame(retrieved_rows).to_csv(
        OUT / f"selected_top{K}_passages.csv",
        index=False
    )

    summary.to_csv(
        OUT / "selected_query_summary.csv"
    )

    with (OUT / "query_case_studies.json").open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            export,
            f,
            indent=2,
            ensure_ascii=False
        )

    with (OUT / "selected_generated_responses.json").open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(
            selected_responses,
            f,
            indent=2,
            ensure_ascii=False
        )

    # Save experiment configuration
    config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seed": SEED,
        "rounds": ROUNDS,
        "k": K,
        "num_queries": NUM_QUERIES,
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "ndcg_gain": NDCG_GAIN,
        "manual_query_ids": args.query_ids,
        "selected_queries": selected,
        "selection_reasons": selection_reasons,
        "qrels_path": str(QRELS_PATH),
        "topics_path": str(topics_path),
        "runs_dir": str(SHARED),
        "run_dir": str(RUN),
        "output_dir": str(OUT),
        "summary": {
            "judged_queries": len(query_ids),
            "retrieval_stages": len(ROUNDS),
            "metric_rows": len(metrics),
            "selected_queries": len(selected),
            "exported_passages": len(retrieved_rows)
        }
    }

    with (OUT / "config.json").open(
        "w", encoding="utf-8"
    ) as f:

        json.dump(config, f, indent=4)

    # Summary
    print("\nSelected queries")

    for i, qid in enumerate(selected, start=1):

        print(
            f"{i}. {qid}: {topics[qid]} | "
            f"Delta nDCG@10: {delta[qid]:+.4f} | "
            f"{selection_reasons[qid]}"
        )

    print("\nnDCG@10 comparison")

    print(
        summary.to_string(
            float_format=lambda x: f"{x:.3f}"
        )
    )

    print("\nOutput files")

    for path in sorted(OUT.iterdir()):

        if path.is_file():
            print(path.name)

    print("\nSaved to:", OUT)
    print("Analysis completed")


if __name__ == "__main__":
    main()
