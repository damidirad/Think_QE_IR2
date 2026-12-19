import argparse
import json
import re
from pathlib import Path

import pandas as pd


def tokenize(text):
    return set(re.findall(r"\b\w+\b", text.lower()))


def analyze(run_dir, qrels_path, dataset, condition, model, seed):
    qrels = pd.read_csv(
        qrels_path,
        sep=r"\s+",
        names=["qid", "unused", "docid", "rel"],
        dtype={"qid": str, "docid": str}
    )

    gold = (
        qrels[qrels.rel >= 2]
        .groupby("qid")["docid"]
        .apply(set)
        .to_dict()
    )

    records = [
        json.loads(line)
        for line in (run_dir / "trajectory.jsonl").read_text().splitlines()
        if line.strip()
    ]

    expected = {"dl19": 43, "dl20": 54}[dataset]

    assert len(records) == expected
    assert len({str(x["query_id"]) for x in records}) == expected
    assert {str(x["query_id"]) for x in records} == set(qrels.qid)

    coverage = {
        tuple(r["round"] for r in x["rounds"])
        for x in records
    }

    assert len(coverage) == 1, coverage

    rounds = next(iter(coverage))
    assert rounds == tuple(range(len(rounds)))

    rows = []

    for record in records:
        qid = str(record["query_id"])
        query = record["query"]

        historical_docs = set()
        historical_gold = set()
        historical_terms = tokenize(query)
        historical_feedback = set()
        previous_top = None

        relevant = gold.get(qid, set())

        for r in record["rounds"]:
            t = r["round"]
            top = set(map(str, r["top_docids"][:5]))

            assert len(top) == 5

            current_gold = top & relevant

            expansions = r.get("expansions", [])
            terms = tokenize(" ".join(expansions))

            feedback = set(map(str, r.get("llm_input_docids", [])))

            rows.append({
                "dataset": dataset,
                "condition": condition,
                "model": model,
                "seed": seed,
                "query_id": qid,
                "round": t,
                "overlap_at_5": (
                    len(top & previous_top) / 5
                    if previous_top is not None else None
                ),
                "new_docs_at_5": len(top - historical_docs),
                "new_gold_at_5": len(current_gold - historical_gold),
                "cumulative_recall_at_5": (
                    len(historical_gold | current_gold) / len(relevant)
                    if relevant else None
                ),
                "lexical_novelty": (
                    len(terms - historical_terms) / len(terms)
                    if terms else None
                ),
                "bm25_query_words": len(re.findall(r"\b\w+\b", r["bm25_query"].lower())),
                "feedback_repetition": (
                    len(feedback & historical_feedback) / len(feedback)
                    if t >= 2 and feedback else None
                )
            })

            historical_docs.update(top)
            historical_gold.update(current_gold)
            historical_terms.update(terms)
            historical_feedback.update(feedback)
            previous_top = top

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--dataset", choices=["dl19", "dl20"], required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--condition", choices=["standard", "noaccum"], required=True)
    parser.add_argument("--model", default="Qwen3.6")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--qrels", type=Path)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "results"
    )

    args = parser.parse_args()

    qrels = args.qrels or (
        Path.home() / ".cache/anserini/topics-and-qrels"
        / f"qrels.{args.dataset}-passage.txt"
    )

    df = analyze(
        args.run_dir,
        qrels,
        args.dataset,
        args.condition,
        args.model,
        args.seed
    )

    out = args.output_dir / args.dataset
    out.mkdir(parents=True, exist_ok=True)

    tag = f"{args.condition}_{args.model}_s{args.seed}"

    df.to_csv(out / f"{tag}_per_query.csv", index=False)

    metrics = [
        "overlap_at_5",
        "new_docs_at_5",
        "new_gold_at_5",
        "cumulative_recall_at_5",
        "lexical_novelty",
        "bm25_query_words",
        "feedback_repetition"
    ]

    summary = df.groupby("round")[metrics].mean()

    summary.to_csv(out / f"{tag}_summary.csv")

    print("Dataset:", args.dataset)
    print("Condition:", args.condition)
    print("Queries:", df.query_id.nunique())
    print("Rounds:", sorted(df["round"].unique()))
    print(summary.round(4).to_string())
    print("Saved:", out)


if __name__ == "__main__":
    main()
