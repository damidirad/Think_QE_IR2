
import argparse
import csv
import json
import re

from datetime import datetime
from pathlib import Path
from statistics import mean


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def jaccard(a, b):
    a = set(a)
    b = set(b)

    return len(a & b) / len(a | b) if a | b else None


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--datasets",
        nargs="+",
        choices=["dl19", "dl20"],
        default=["dl19", "dl20"]
    )

    parser.add_argument(
        "--model",
        default="Qwen3.6"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=0
    )

    parser.add_argument(
        "--runs-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0920/thinkqe/outputs"
        )
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0915/retrieval_analysis/"
            "query_expansion_analysis"
        )
    )

    args = parser.parse_args()

    expected_queries = {
        "dl19": 43,
        "dl20": 54
    }

    query_rows = []
    expansion_rows = []
    detailed_records = []
    summary_rows = []
    source_files = []

    for dataset in args.datasets:

        run_dir = (
            args.runs_dir
            / f"{dataset}_{args.model}__batched_s{args.seed}"
        )

        trajectory_path = run_dir / "trajectory.jsonl"

        source_files.append(str(trajectory_path))

        print(f"\nDataset: {dataset}")
        print(f"Source: {trajectory_path}")

        seen_qids = set()

        with trajectory_path.open(encoding="utf-8") as f:

            for line in f:

                record = json.loads(line)

                qid = str(record["query_id"])
                original_query = record["query"]

                if qid in seen_qids:
                    raise ValueError(f"Duplicate query: {qid}")

                seen_qids.add(qid)

                rounds = {
                    item["round"]: item
                    for item in record["rounds"]
                }

                if (
                    len(record["rounds"]) != 4
                    or set(rounds) != {0, 1, 2, 3}
                ):
                    raise ValueError(
                        f"Unexpected rounds for query {qid}"
                    )

                original_terms = set(
                    tokenize(original_query)
                )

                historical_terms = original_terms.copy()
                previous_expansion_terms = set()

                for r in [1, 2, 3]:

                    current = rounds[r]

                    expansions = current["expansions"]
                    responses = current["responses"]

                    bm25_query = current["bm25_query"]

                    previous_bm25_query = (
                        rounds[r - 1]["bm25_query"]
                    )

                    if (
                        not isinstance(expansions, list)
                        or not all(
                            isinstance(e, str)
                            for e in expansions
                        )
                    ):
                        raise ValueError(
                            f"Invalid expansions: {qid}, round {r}"
                        )

                    if len(expansions) != len(responses):
                        raise ValueError(
                            f"Response/expansion mismatch: "
                            f"{qid}, round {r}"
                        )

                    if not expansions:
                        raise ValueError(
                            f"No expansions: {qid}, round {r}"
                        )

                    expansion_tokens = [
                        token
                        for expansion in expansions
                        for token in tokenize(expansion)
                    ]

                    expansion_terms = set(expansion_tokens)

                    bm25_tokens = tokenize(bm25_query)
                    bm25_terms = set(bm25_tokens)

                    previous_bm25_terms = set(
                        tokenize(previous_bm25_query)
                    )

                    new_terms = (
                        expansion_terms - historical_terms
                    )

                    repeated_terms = (
                        expansion_terms & historical_terms
                    )

                    terms_outside_original = (
                        expansion_terms - original_terms
                    )

                    row = {
                        "dataset": dataset,
                        "model": args.model,
                        "seed": args.seed,
                        "query_id": qid,
                        "round": r,
                        "original_query": original_query,
                        "num_expansions": len(expansions),
                        "original_query_words": len(
                            tokenize(original_query)
                        ),
                        "expansion_words": len(
                            expansion_tokens
                        ),
                        "unique_expansion_terms": len(
                            expansion_terms
                        ),
                        "new_expansion_terms": len(
                            new_terms
                        ),
                        "repeated_expansion_terms": len(
                            repeated_terms
                        ),
                        "terms_outside_original": len(
                            terms_outside_original
                        ),
                        "lexical_novelty": (
                            len(new_terms) / len(expansion_terms)
                            if expansion_terms else None
                        ),
                        "original_query_jaccard": jaccard(
                            expansion_terms,
                            original_terms
                        ),
                        "previous_expansion_jaccard": (
                            jaccard(
                                expansion_terms,
                                previous_expansion_terms
                            )
                            if r >= 2 else None
                        ),
                        "bm25_query_words": len(
                            bm25_tokens
                        ),
                        "bm25_unique_terms": len(
                            bm25_terms
                        ),
                        "bm25_new_terms": len(
                            bm25_terms - previous_bm25_terms
                        ),
                        "bm25_removed_terms": len(
                            previous_bm25_terms - bm25_terms
                        ),
                        "bm25_previous_round_jaccard": jaccard(
                            bm25_terms,
                            previous_bm25_terms
                        ),
                        "context_size": len(
                            current["llm_input_docids"]
                        ),
                        "filter_rejections": len(
                            current["skipped_by_filter"]
                        )
                    }

                    query_rows.append(row)

                    for i, expansion in enumerate(
                        expansions, start=1
                    ):

                        tokens = tokenize(expansion)

                        expansion_rows.append({
                            "dataset": dataset,
                            "model": args.model,
                            "seed": args.seed,
                            "query_id": qid,
                            "round": r,
                            "expansion_id": i,
                            "original_query": original_query,
                            "expansion": expansion,
                            "expansion_words": len(tokens),
                            "unique_terms": len(set(tokens))
                        })

                    detailed_records.append({
                        **row,
                        "expansions": expansions,
                        "bm25_query": bm25_query,
                        "previous_bm25_query":
                            previous_bm25_query,
                        "new_expansion_terms_list":
                            sorted(new_terms),
                        "repeated_expansion_terms_list":
                            sorted(repeated_terms),
                        "llm_input_docids":
                            current["llm_input_docids"],
                        "skipped_by_filter":
                            current["skipped_by_filter"],
                        "retrieved_top5_docids":
                            current["top_docids"][:5]
                    })

                    historical_terms.update(expansion_terms)

                    previous_expansion_terms = (
                        expansion_terms.copy()
                    )

        if len(seen_qids) != expected_queries[dataset]:
            raise ValueError(
                f"{dataset}: expected "
                f"{expected_queries[dataset]} queries, "
                f"found {len(seen_qids)}"
            )

        print(f"Queries extracted: {len(seen_qids)}")

    metrics = [
        "num_expansions",
        "expansion_words",
        "unique_expansion_terms",
        "new_expansion_terms",
        "repeated_expansion_terms",
        "lexical_novelty",
        "original_query_jaccard",
        "previous_expansion_jaccard",
        "bm25_query_words",
        "bm25_unique_terms",
        "bm25_new_terms",
        "bm25_removed_terms",
        "bm25_previous_round_jaccard"
    ]

    for dataset in args.datasets:

        for r in [1, 2, 3]:

            selected = [
                row for row in query_rows
                if row["dataset"] == dataset
                and row["round"] == r
            ]

            summary = {
                "dataset": dataset,
                "model": args.model,
                "seed": args.seed,
                "round": r,
                "observations": len(selected)
            }

            for metric in metrics:

                values = [
                    row[metric]
                    for row in selected
                    if row[metric] is not None
                ]

                summary[metric] = (
                    mean(values) if values else None
                )

            summary_rows.append(summary)

    expected_observations = sum(
        expected_queries[d] * 3
        for d in args.datasets
    )

    if len(query_rows) != expected_observations:
        raise ValueError(
            "Unexpected number of query-round observations"
        )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = (
        args.output_dir
        / f"{args.model}_s{args.seed}_{timestamp}"
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    write_csv(
        output_dir / "query_expansion_per_round.csv",
        query_rows
    )

    write_csv(
        output_dir / "individual_expansions.csv",
        expansion_rows
    )

    write_csv(
        output_dir / "query_expansion_summary.csv",
        summary_rows
    )

    write_json(
        output_dir / "query_expansion_details.json",
        detailed_records
    )

    write_json(
        output_dir / "config.json",
        {
            "datasets": args.datasets,
            "model": args.model,
            "seed": args.seed,
            "rounds": [1, 2, 3],
            "source": "recorded_trajectory",
            "source_files": source_files,
            "tokenization": "lowercase_regex_word_tokens",
            "lexical_novelty_reference":
                "original_query_and_all_previous_expansions",
            "stemming": False,
            "stopword_removal": False,
            "timestamp": timestamp
        }
    )

    print("\nExtraction completed")

    print(f"Query-round observations: {len(query_rows)}")
    print(f"Individual expansions: {len(expansion_rows)}")

    for row in summary_rows:

        print(
            f"{row['dataset']} | "
            f"Round {row['round']} | "
            f"Mean expansion words: "
            f"{row['expansion_words']:.2f} | "
            f"Lexical novelty: "
            f"{row['lexical_novelty']} | "
            f"Mean BM25 query words: "
            f"{row['bm25_query_words']:.2f}"
        )

    print(f"\nResults saved to: {output_dir}")


if __name__ == "__main__":
    main()
