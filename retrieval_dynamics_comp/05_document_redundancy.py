import argparse
import json
from pathlib import Path
from functools import lru_cache

import numpy as np
import pandas as pd


EXPECTED_QUERIES = {
    "dl19": 43,
    "dl20": 54
}

EXPECTED_JUDGMENTS = {
    "dl19": 9260,
    "dl20": 11386
}

NEW_BLACKLIST_REASON = (
    "top_k_two_rounds_ago (added to blacklist)"
)

EXISTING_BLACKLIST_REASON = "blacklisted"


def load_json(path):

    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open(encoding="utf-8") as f:
        return json.load(f)


def load_trajectory(path):

    if not path.is_file():
        raise FileNotFoundError(path)

    records = {}

    with path.open(encoding="utf-8") as f:

        for line_number, line in enumerate(f, start=1):

            if not line.strip():
                continue

            try:
                record = json.loads(line)

            except json.JSONDecodeError as e:

                raise ValueError(
                    f"Invalid JSON in {path}, "
                    f"physical line {line_number}"
                ) from e

            qid = str(record["query_id"])

            if qid in records:
                raise ValueError(
                    f"Duplicate trajectory query: {qid}"
                )

            rounds = {
                r["round"]: r
                for r in record["rounds"]
            }

            if len(rounds) != len(record["rounds"]):
                raise ValueError(
                    f"Duplicate trajectory rounds: {qid}"
                )

            records[qid] = rounds

    return records


def create_passage_reader(index_path, index_name):

    from pyserini.search.lucene import LuceneSearcher

    if index_path is not None:

        if not index_path.is_dir():
            raise FileNotFoundError(index_path)

        searcher = LuceneSearcher(str(index_path))

    else:

        searcher = LuceneSearcher.from_prebuilt_index(
            index_name
        )

    @lru_cache(maxsize=None)
    def get_passage(docid):

        docid = str(docid)

        doc = searcher.doc(docid)

        if doc is None:
            raise ValueError(
                f"Document not found in Lucene: {docid}"
            )

        raw = doc.raw()

        if raw is None:
            raise ValueError(
                f"No stored raw document: {docid}"
            )

        data = json.loads(raw)

        if "contents" not in data:
            raise ValueError(
                f"Missing contents field: {docid}"
            )

        passage = data["contents"]

        if not isinstance(passage, str):
            raise ValueError(
                f"Invalid passage text: {docid}"
            )

        if not passage.strip():
            raise ValueError(
                f"Empty passage text: {docid}"
            )

        return passage

    return get_passage


def resolve_runtime_settings(
    runtime,
    args,
    seed
):

    runtime_k = runtime.get("keep_passage_num")

    runtime_filter = runtime.get(
        "use_passage_filter",
        runtime.get("filter")
    )

    runtime_accumulate = runtime.get("accumulate")

    runtime_format = runtime.get(
        "top_passages_format"
    )

    if runtime_k is not None:

        if type(runtime_k) is not int or runtime_k <= 0:
            raise ValueError(
                f"Seed {seed}: invalid keep_passage_num"
            )

        if (
            args.context_k is not None
            and args.context_k != runtime_k
        ):
            raise ValueError(
                f"Seed {seed}: context size mismatch"
            )

        context_k = runtime_k

    elif args.context_k is not None:

        context_k = args.context_k

    else:

        raise ValueError(
            f"Seed {seed}: context size unavailable. "
            "Specify --context-k."
        )

    if runtime_filter is not None:

        if not isinstance(runtime_filter, bool):
            raise ValueError(
                f"Seed {seed}: invalid filtering setting"
            )

        if args.filter_mode != "auto":

            requested_filter = (
                args.filter_mode == "enabled"
            )

            if requested_filter != runtime_filter:
                raise ValueError(
                    f"Seed {seed}: filtering mode mismatch"
                )

        filter_enabled = runtime_filter

    elif args.filter_mode != "auto":

        filter_enabled = (
            args.filter_mode == "enabled"
        )

    else:

        raise ValueError(
            f"Seed {seed}: filtering mode unavailable. "
            "Specify --filter-mode."
        )

    if (
        runtime_accumulate is not None
        and not isinstance(runtime_accumulate, bool)
    ):
        raise ValueError(
            f"Seed {seed}: invalid accumulation setting"
        )

    format_aliases = {
        "text": "text",
        "texts": "text",
        "docids": "docids"
    }

    if runtime_format is not None:

        if runtime_format not in format_aliases:
            raise ValueError(
                f"Unsupported passage format: "
                f"{runtime_format}"
            )

        passage_format = format_aliases[runtime_format]

        if (
            args.passage_format != "auto"
            and args.passage_format != passage_format
        ):
            raise ValueError(
                f"Seed {seed}: passage format mismatch"
            )

    elif args.passage_format != "auto":

        passage_format = args.passage_format

    else:

        raise ValueError(
            f"Seed {seed}: passage format unavailable. "
            "Specify --passage-format text or docids."
        )

    return {
        "context_k": context_k,
        "filter_enabled": filter_enabled,
        "accumulate": runtime_accumulate,
        "passage_format": passage_format
    }


def load_candidate_passages(
    run,
    candidate_rounds,
    query_ids,
    source_files
):

    passages = {}

    for r in candidate_rounds:

        path = run / (
            f"bm25-aug{r}_result_retrieval"
            ".trectop-psgs.json"
        )

        raw = load_json(path)

        source_files.append(str(path))

        if not isinstance(raw, dict):
            raise ValueError(
                f"Invalid candidate format: {path}"
            )

        missing_queries = query_ids - set(raw)

        if missing_queries:
            raise ValueError(
                f"Round {r}: missing queries "
                f"{sorted(missing_queries)}"
            )

        passages[r] = {}

        for qid in sorted(query_ids):

            candidates = raw[qid]

            if (
                not isinstance(candidates, list)
                or not candidates
            ):
                raise ValueError(
                    f"Query {qid}, round {r}: "
                    "invalid candidate list"
                )

            if not all(
                isinstance(p, str)
                for p in candidates
            ):
                raise ValueError(
                    f"Query {qid}, round {r}: "
                    "expected candidate strings"
                )

            passages[r][qid] = candidates

        print(
            f"Candidate round {r} | "
            f"Queries: {len(passages[r])}"
        )

    return passages


def reconstruct_filtering(
    candidates,
    history,
    blacklist,
    context_k,
    filter_enabled
):

    accepted = []

    inspected = 0

    blacklist_rejections = 0

    new_blacklist_additions = 0

    for passage in candidates:

        inspected += 1

        if filter_enabled:

            if passage in blacklist:

                blacklist_rejections += 1
                continue

            if passage in history:

                blacklist.add(passage)

                new_blacklist_additions += 1
                continue

        accepted.append(passage)

        if len(accepted) >= context_k:
            break

    return {
        "accepted": accepted,
        "inspected": inspected,
        "blacklist_rejections": blacklist_rejections,
        "new_blacklist_additions": new_blacklist_additions
    }


def validate_recorded_filtering(
    candidates,
    history,
    blacklist,
    recorded_round,
    context_k,
    filter_enabled,
    qid,
    seed,
    r
):

    accepted = recorded_round["llm_input_docids"]

    skipped = recorded_round["skipped_by_filter"]

    if not isinstance(accepted, list):
        raise ValueError(
            f"Invalid accepted context: {qid}, {r}"
        )

    if not isinstance(skipped, list):
        raise ValueError(
            f"Invalid skipped candidates: {qid}, {r}"
        )

    if not all(
        isinstance(docid, str)
        for docid in accepted
    ):
        raise ValueError(
            f"Invalid accepted document IDs: {qid}, {r}"
        )

    if len(accepted) != context_k:
        raise ValueError(
            f"Query {qid}, seed {seed}, round {r}: "
            f"expected {context_k} accepted passages, "
            f"found {len(accepted)}"
        )

    if len(accepted) != len(set(accepted)):
        raise ValueError(
            f"Duplicate accepted document IDs: {qid}, {r}"
        )

    inspected = len(accepted) + len(skipped)

    if inspected > len(candidates):
        raise ValueError(
            f"Inspected rank exceeds saved candidates: "
            f"{qid}, {r}"
        )

    skipped_by_rank = {}

    for event in skipped:

        rank = event["rank"]

        if type(rank) is not int:
            raise ValueError(
                f"Invalid rejection rank: {qid}, {r}"
            )

        if not 1 <= rank <= inspected:
            raise ValueError(
                f"Rejection rank outside inspected range: "
                f"{qid}, {r}"
            )

        if rank in skipped_by_rank:
            raise ValueError(
                f"Duplicate rejection rank: {qid}, {r}"
            )

        if candidates[rank - 1] != event["docid"]:
            raise ValueError(
                f"Rejected document/rank mismatch: "
                f"{qid}, {r}"
            )

        skipped_by_rank[rank] = event

    expected_accepted = []

    blacklist_rejections = 0

    new_blacklist_additions = 0

    for rank, docid in enumerate(
        candidates[:inspected],
        start=1
    ):

        expected_reason = None

        if filter_enabled:

            if docid in blacklist:

                expected_reason = (
                    EXISTING_BLACKLIST_REASON
                )

            elif docid in history:

                expected_reason = (
                    NEW_BLACKLIST_REASON
                )

        event = skipped_by_rank.get(rank)

        if expected_reason is None:

            if event is not None:
                raise ValueError(
                    f"Unexpected rejection: "
                    f"query {qid}, round {r}, rank {rank}"
                )

            expected_accepted.append(docid)

            if (
                len(expected_accepted) == context_k
                and rank != inspected
            ):
                raise ValueError(
                    f"Selection continued after context "
                    f"was filled: {qid}, {r}"
                )

        else:

            if event is None:
                raise ValueError(
                    f"Missing rejection: "
                    f"query {qid}, round {r}, rank {rank}"
                )

            if event["reason"] != expected_reason:
                raise ValueError(
                    f"Rejection reason mismatch: "
                    f"query {qid}, round {r}, rank {rank}"
                )

            if expected_reason == EXISTING_BLACKLIST_REASON:

                blacklist_rejections += 1

            else:

                blacklist.add(docid)

                new_blacklist_additions += 1

    if expected_accepted != accepted:
        raise ValueError(
            f"Recorded context mismatch: "
            f"query {qid}, seed {seed}, round {r}"
        )

    return {
        "accepted": accepted,
        "inspected": inspected,
        "blacklist_rejections": blacklist_rejections,
        "new_blacklist_additions": new_blacklist_additions
    }


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Analyse ThinkQE exact passage redundancy "
            "and filtering behaviour."
        )
    )

    parser.add_argument(
        "--experiment-dir",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(
            "/scratch-shared/scur0915/retrieval_analysis"
        )
    )

    parser.add_argument(
        "--context-k",
        type=int,
        default=None
    )

    parser.add_argument(
        "--filter-mode",
        choices=["auto", "enabled", "disabled"],
        default="auto"
    )

    parser.add_argument(
        "--passage-format",
        choices=["auto", "text", "docids"],
        default="auto"
    )

    parser.add_argument(
        "--lucene-index",
        type=Path,
        default=None
    )

    parser.add_argument(
        "--index-name",
        default="msmarco-v1-passage"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    args = parser.parse_args()

    BASE = args.base_dir

    OUT = (
        args.experiment_dir
        if args.experiment_dir.is_absolute()
        else BASE / args.experiment_dir
    )

    CONFIG_PATH = OUT / "config.json"

    if not OUT.is_dir():
        raise FileNotFoundError(OUT)

    if args.context_k is not None and args.context_k <= 0:
        parser.error("--context-k must be positive")

    config = load_json(CONFIG_PATH)

    DATASET = config["dataset"]

    MODEL = config["model"]

    CONDITION = config["condition"]

    ABLATION = config.get("ablation")

    SEEDS = sorted(config["seeds"])

    ROUNDS = sorted(config["rounds"])

    RUNS = Path(config["runs_dir"])

    QRELS_PATH = Path(config["qrels_path"])

    ABLATION_TAG = f"{ABLATION}_" if ABLATION else ""

    if DATASET not in EXPECTED_QUERIES:
        raise ValueError(
            f"Unsupported dataset: {DATASET}"
        )

    if (
        not SEEDS
        or len(SEEDS) != len(set(SEEDS))
        or min(SEEDS) < 0
    ):
        raise ValueError(
            "Invalid seed configuration"
        )

    if (
        not ROUNDS
        or ROUNDS != list(range(ROUNDS[-1] + 1))
    ):
        raise ValueError(
            "Expected consecutive rounds starting at 0"
        )

    GENERATION_ROUNDS = [
        r for r in ROUNDS
        if r > 0
    ]

    if not GENERATION_ROUNDS:
        raise ValueError(
            "At least one expansion round is required"
        )

    CANDIDATE_ROUNDS = [
        r - 1 for r in GENERATION_ROUNDS
    ]

    if not RUNS.is_dir():
        raise FileNotFoundError(RUNS)

    if not QRELS_PATH.is_file():
        raise FileNotFoundError(QRELS_PATH)

    run_directories = {}

    runtime_configs = {}

    resolved_settings = {}

    source_files = []

    for seed in SEEDS:

        run = RUNS / (
            f"{DATASET}_{MODEL}__"
            f"{ABLATION_TAG}batched_s{seed}"
        )

        if not run.is_dir():
            raise FileNotFoundError(run)

        run_directories[seed] = run

        runtime_path = run / "run_config.json"

        if runtime_path.is_file():

            runtime = load_json(runtime_path)

            runtime_args = runtime.get(
                "args",
                runtime
            )

            source_files.append(str(runtime_path))

        else:

            runtime_args = {}

        if not isinstance(runtime_args, dict):
            raise ValueError(
                f"Invalid runtime configuration: {seed}"
            )

        runtime_configs[seed] = runtime_args

        resolved_settings[seed] = (
            resolve_runtime_settings(
                runtime_args,
                args,
                seed
            )
        )

    context_sizes = {
        settings["context_k"]
        for settings in resolved_settings.values()
    }

    filter_settings = {
        settings["filter_enabled"]
        for settings in resolved_settings.values()
    }

    passage_formats = {
        settings["passage_format"]
        for settings in resolved_settings.values()
    }

    accumulation_settings = {
        settings["accumulate"]
        for settings in resolved_settings.values()
        if settings["accumulate"] is not None
    }

    if len(context_sizes) != 1:
        raise ValueError(
            "Context sizes differ across seeds"
        )

    if len(filter_settings) != 1:
        raise ValueError(
            "Filtering settings differ across seeds"
        )

    if len(passage_formats) != 1:
        raise ValueError(
            "Passage formats differ across seeds"
        )

    if len(accumulation_settings) > 1:
        raise ValueError(
            "Accumulation settings differ across seeds"
        )

    K = next(iter(context_sizes))

    FILTER_ENABLED = next(iter(filter_settings))

    PASSAGE_FORMAT = next(iter(passage_formats))

    ACCUMULATE = (
        next(iter(accumulation_settings))
        if accumulation_settings
        and all(
            settings["accumulate"] is not None
            for settings in resolved_settings.values()
        )
        else None
    )

    FILTER_TAG = (
        "enabled"
        if FILTER_ENABLED
        else "disabled"
    )

    USE_TRAJECTORY = (
        PASSAGE_FORMAT == "docids"
    )

    if USE_TRAJECTORY:

        ANALYSIS_TYPE = (
            "recorded_filtering_exact_passage_text"
        )

        SAVE = OUT / (
            f"document_redundancy_trajectory"
            f"_context{K}"
            f"_filter-{FILTER_TAG}"
        )

    else:

        ANALYSIS_TYPE = (
            "reconstructed_passage_filtering"
        )

        SAVE = OUT / (
            f"document_redundancy"
            f"_context{K}"
            f"_filter-{FILTER_TAG}"
        )

    if SAVE.exists() and not SAVE.is_dir():
        raise NotADirectoryError(SAVE)

    if (
        SAVE.exists()
        and any(SAVE.iterdir())
        and not args.overwrite
    ):
        raise FileExistsError(
            f"Output directory already contains files: "
            f"{SAVE}\n"
            "Use --overwrite to regenerate results."
        )

    print("Configuration")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Seeds:", SEEDS)
    print("Retrieval rounds:", ROUNDS)
    print("Generation rounds:", GENERATION_ROUNDS)
    print("Candidate rounds:", CANDIDATE_ROUNDS)
    print("Context size:", K)
    print("Filtering enabled:", FILTER_ENABLED)
    print("Accumulation enabled:", ACCUMULATE)
    print("Passage format:", PASSAGE_FORMAT)
    print("Using recorded trajectory:", USE_TRAJECTORY)
    print("Analysis type:", ANALYSIS_TYPE)
    print("Source:", RUNS)
    print("Output:", SAVE)

    qrels = pd.read_csv(
        QRELS_PATH,
        dtype={
            "query_id": str,
            "doc_id": str
        }
    )

    required_columns = {
        "query_id",
        "doc_id",
        "relevance",
        "dataset"
    }

    if not required_columns.issubset(qrels.columns):
        raise ValueError(
            "Invalid qrels CSV columns"
        )

    qrels = qrels[
        qrels.dataset == DATASET
    ].copy()

    if qrels[
        ["query_id", "doc_id"]
    ].isna().any().any():
        raise ValueError(
            "Missing ground-truth identifiers"
        )

    if qrels.duplicated(
        ["query_id", "doc_id"]
    ).any():
        raise ValueError(
            "Duplicate ground-truth judgments"
        )

    if not qrels.relevance.isin(
        [0, 1, 2, 3]
    ).all():
        raise ValueError(
            "Invalid relevance grades"
        )

    if len(qrels) != EXPECTED_JUDGMENTS[DATASET]:
        raise ValueError(
            f"Unexpected judgment count: {len(qrels)}"
        )

    query_ids = set(qrels.query_id)

    if len(query_ids) != EXPECTED_QUERIES[DATASET]:
        raise ValueError(
            f"Unexpected query count: {len(query_ids)}"
        )

    print("\nJudged queries:", len(query_ids))

    get_passage = None

    if USE_TRAJECTORY:

        print("\nInitialising Lucene passage reader")

        get_passage = create_passage_reader(
            args.lucene_index,
            args.index_name
        )

    rows = []

    for seed in SEEDS:

        print(f"\nProcessing seed {seed}")

        run = run_directories[seed]

        passages = load_candidate_passages(
            run,
            CANDIDATE_ROUNDS,
            query_ids,
            source_files
        )

        trajectories = None

        if USE_TRAJECTORY:

            trajectory_path = (
                run / "trajectory.jsonl"
            )

            trajectories = load_trajectory(
                trajectory_path
            )

            source_files.append(
                str(trajectory_path)
            )

            if set(trajectories) != query_ids:
                raise ValueError(
                    f"Trajectory query set mismatch: "
                    f"seed {seed}"
                )

            for qid in sorted(query_ids):

                trajectory_rounds = trajectories[qid]

                if set(trajectory_rounds) != set(ROUNDS):
                    raise ValueError(
                        f"Unexpected trajectory rounds: "
                        f"{qid}"
                    )

                for r in CANDIDATE_ROUNDS:

                    logged_ids = trajectory_rounds[r][
                        "top_docids"
                    ]

                    if passages[r][qid] != logged_ids:
                        raise ValueError(
                            f"Candidate/trajectory mismatch: "
                            f"query {qid}, round {r}"
                        )

            print(
                "Trajectory queries validated:",
                len(trajectories)
            )

        for qid in sorted(query_ids):

            blacklist = set()

            seen_context = set()

            previous_context = set()

            seen_context_ids = set()

            previous_context_ids = set()

            for r in GENERATION_ROUNDS:

                candidates = passages[r - 1][qid]

                history = (
                    set(passages[r - 2][qid][:K])
                    if r >= 2
                    else set()
                )

                if USE_TRAJECTORY:

                    filtering = validate_recorded_filtering(
                        candidates=candidates,
                        history=history,
                        blacklist=blacklist,
                        recorded_round=trajectories[qid][r],
                        context_k=K,
                        filter_enabled=FILTER_ENABLED,
                        qid=qid,
                        seed=seed,
                        r=r
                    )

                    accepted_ids = filtering["accepted"]

                    accepted = [
                        get_passage(docid)
                        for docid in accepted_ids
                    ]

                    raw_top_k = [
                        get_passage(docid)
                        for docid in candidates[:K]
                    ]

                    history_text = {
                        get_passage(docid)
                        for docid in history
                    }

                else:

                    filtering = reconstruct_filtering(
                        candidates=candidates,
                        history=history,
                        blacklist=blacklist,
                        context_k=K,
                        filter_enabled=FILTER_ENABLED
                    )

                    accepted = filtering["accepted"]

                    raw_top_k = candidates[:K]

                    history_text = history

                inspected = filtering["inspected"]

                blacklist_rejections = filtering[
                    "blacklist_rejections"
                ]

                new_blacklist_additions = filtering[
                    "new_blacklist_additions"
                ]

                rejected = (
                    blacklist_rejections
                    + new_blacklist_additions
                )

                if inspected != rejected + len(accepted):
                    raise ValueError(
                        "Inconsistent filtering event counts"
                    )

                if len(accepted) > K:
                    raise ValueError(
                        "Accepted passages exceed context size"
                    )

                if not FILTER_ENABLED and rejected != 0:
                    raise ValueError(
                        "Rejections with filtering disabled"
                    )

                if not FILTER_ENABLED and blacklist:
                    raise ValueError(
                        "Blacklist updated with filtering disabled"
                    )

                incomplete_context = int(
                    len(accepted) < K
                )

                candidate_exhausted = int(
                    incomplete_context
                    and inspected == len(candidates)
                )

                accepted_set = set(accepted)

                repeated_previous = (
                    accepted_set & previous_context
                )

                repeated_historical = (
                    accepted_set & seen_context
                )

                new_context = (
                    accepted_set - seen_context
                )

                raw_top_k_set = set(raw_top_k)

                raw_history_overlap = (
                    len(raw_top_k_set & history_text)
                    if r >= 2
                    else np.nan
                )

                row = {
                    "query_id": qid,
                    "seed": seed,
                    "round": r,
                    "candidate_round": r - 1,
                    "available_candidates": len(candidates),
                    "inspected_candidates": inspected,
                    "accepted_passages": len(accepted),
                    "blacklist_rejections": blacklist_rejections,
                    "new_blacklist_additions": new_blacklist_additions,
                    "total_rejected": rejected,
                    "rejection_rate": (
                        rejected / inspected
                        if inspected
                        else 0
                    ),
                    "blacklist_size": len(blacklist),
                    "unique_accepted_passages": len(accepted_set),
                    "replacement_candidates": max(
                        0,
                        inspected - K
                    ),
                    "incomplete_context": incomplete_context,
                    "candidate_exhausted": candidate_exhausted,
                    "duplicate_accepted_passages": (
                        len(accepted) - len(accepted_set)
                    ),
                    "raw_top_k_history_overlap": raw_history_overlap,
                    "repeated_previous_context": (
                        len(repeated_previous)
                        if r >= 2
                        else np.nan
                    ),
                    "repeated_historical_context": (
                        len(repeated_historical)
                        if r >= 2
                        else np.nan
                    ),
                    "new_context_passages": len(new_context),
                    "context_repetition_rate": (
                        len(repeated_historical)
                        / len(accepted_set)
                        if r >= 2 and accepted_set
                        else np.nan
                    )
                }

                if USE_TRAJECTORY:

                    accepted_id_set = set(accepted_ids)

                    repeated_previous_ids = (
                        accepted_id_set
                        & previous_context_ids
                    )

                    repeated_historical_ids = (
                        accepted_id_set
                        & seen_context_ids
                    )

                    new_context_ids = (
                        accepted_id_set
                        - seen_context_ids
                    )

                    raw_top_k_ids = set(
                        candidates[:K]
                    )

                    row.update({
                        "unique_accepted_docids": (
                            len(accepted_id_set)
                        ),
                        "duplicate_accepted_docids": (
                            len(accepted_ids)
                            - len(accepted_id_set)
                        ),
                        "raw_top_k_history_overlap_docids": (
                            len(raw_top_k_ids & history)
                            if r >= 2
                            else np.nan
                        ),
                        "repeated_previous_context_docids": (
                            len(repeated_previous_ids)
                            if r >= 2
                            else np.nan
                        ),
                        "repeated_historical_context_docids": (
                            len(repeated_historical_ids)
                            if r >= 2
                            else np.nan
                        ),
                        "new_context_docids": (
                            len(new_context_ids)
                        ),
                        "context_repetition_rate_docids": (
                            len(repeated_historical_ids)
                            / len(accepted_id_set)
                            if r >= 2 and accepted_id_set
                            else np.nan
                        ),
                        "blacklist_size_text": (
                            len({
                                get_passage(docid)
                                for docid in blacklist
                            })
                        )
                    })

                    seen_context_ids.update(
                        accepted_id_set
                    )

                    previous_context_ids = (
                        accepted_id_set
                    )

                rows.append(row)

                seen_context.update(
                    accepted_set
                )

                previous_context = accepted_set

    results = pd.DataFrame(rows)

    expected_observations = (
        len(query_ids)
        * len(SEEDS)
        * len(GENERATION_ROUNDS)
    )

    if len(results) != expected_observations:
        raise ValueError(
            f"Expected {expected_observations} observations, "
            f"found {len(results)}"
        )

    if results.duplicated([
        "query_id",
        "seed",
        "round"
    ]).any():
        raise ValueError(
            "Duplicate redundancy observations"
        )

    if results.loc[
        results["round"] == 1,
        "total_rejected"
    ].sum() != 0:
        raise ValueError(
            "Unexpected filtering rejections in round 1"
        )

    if not FILTER_ENABLED:

        if results["total_rejected"].sum() != 0:
            raise ValueError(
                "Unexpected rejections in no-filter experiment"
            )

        if results["blacklist_size"].sum() != 0:
            raise ValueError(
                "Unexpected blacklist entries"
            )

    exhausted = results[
        results["candidate_exhausted"] == 1
    ]

    if not exhausted.empty:

        examples = exhausted[
            ["query_id", "seed", "round"]
        ].head(10)

        raise ValueError(
            "Saved candidate passages were exhausted "
            "before the context was filled.\n"
            f"{examples.to_string(index=False)}"
        )

    metric_columns = [
        column
        for column in results.columns
        if column not in [
            "query_id",
            "seed",
            "round",
            "candidate_round"
        ]
    ]

    query_means = (
        results.groupby([
            "query_id",
            "round"
        ])[metric_columns]
        .mean()
        .reset_index()
    )

    expected_query_rows = (
        len(query_ids)
        * len(GENERATION_ROUNDS)
    )

    if len(query_means) != expected_query_rows:
        raise ValueError(
            f"Expected {expected_query_rows} query rows, "
            f"found {len(query_means)}"
        )

    summary = (
        query_means.groupby("round")[metric_columns]
        .mean()
    )

    std = (
        query_means.groupby("round")[metric_columns]
        .std()
    )

    valid_per_seed = (
        results.groupby("round")[metric_columns]
        .count()
    )

    valid_per_query = (
        query_means.groupby("round")[metric_columns]
        .count()
    )

    total_columns = [
        "inspected_candidates",
        "accepted_passages",
        "blacklist_rejections",
        "new_blacklist_additions",
        "total_rejected",
        "incomplete_context",
        "candidate_exhausted",
        "duplicate_accepted_passages"
    ]

    if USE_TRAJECTORY:

        total_columns.append(
            "duplicate_accepted_docids"
        )

    totals = (
        results.groupby("round")[total_columns]
        .sum()
    )

    totals["pooled_rejection_rate"] = (
        totals["total_rejected"]
        / totals["inspected_candidates"].replace(
            0,
            np.nan
        )
    )

    affected = (
        results.groupby("round")
        .total_rejected
        .apply(lambda x: 100 * x.gt(0).mean())
    )

    diagnostics = (
        results.groupby("round")
        .agg(
            observations=(
                "query_id",
                "size"
            ),
            affected_contexts=(
                "total_rejected",
                lambda x: int(x.gt(0).sum())
            ),
            incomplete_contexts=(
                "incomplete_context",
                "sum"
            ),
            contexts_with_duplicates=(
                "duplicate_accepted_passages",
                lambda x: int(x.gt(0).sum())
            )
        )
    )

    diagnostics["filter_affected_percent"] = (
        affected
    )

    diagnostics["incomplete_context_percent"] = (
        100
        * diagnostics["incomplete_contexts"]
        / diagnostics["observations"]
    )

    diagnostics["contexts_with_duplicates_percent"] = (
        100
        * diagnostics["contexts_with_duplicates"]
        / diagnostics["observations"]
    )

    passage_cache_info = None

    if USE_TRAJECTORY:

        cache_info = get_passage.cache_info()

        passage_cache_info = {
            "unique_passages_loaded": cache_info.currsize,
            "cache_hits": cache_info.hits,
            "cache_misses": cache_info.misses
        }

        print("\nPassage recovery")
        print(
            "Unique passages loaded:",
            cache_info.currsize
        )
        print("Cache hits:", cache_info.hits)
        print("Cache misses:", cache_info.misses)

    SAVE.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        SAVE / "redundancy_per_seed.csv",
        index=False
    )

    query_means.to_csv(
        SAVE / "redundancy_per_query.csv",
        index=False
    )

    summary.to_csv(
        SAVE / "redundancy_summary.csv"
    )

    std.to_csv(
        SAVE / "redundancy_std.csv"
    )

    totals.to_csv(
        SAVE / "redundancy_totals.csv"
    )

    diagnostics.to_csv(
        SAVE / "redundancy_diagnostics.csv"
    )

    valid_per_seed.to_csv(
        SAVE / "valid_observations_per_seed.csv"
    )

    valid_per_query.to_csv(
        SAVE / "valid_observations_per_query.csv"
    )

    analysis_config = {
        "dataset": DATASET,
        "model": MODEL,
        "condition": CONDITION,
        "ablation": ABLATION,
        "seeds": SEEDS,
        "retrieval_rounds": ROUNDS,
        "generation_rounds": GENERATION_ROUNDS,
        "candidate_rounds": CANDIDATE_ROUNDS,
        "context_k": K,
        "filter_enabled": FILTER_ENABLED,
        "accumulate": ACCUMULATE,
        "requested_filter_mode": args.filter_mode,
        "requested_context_k": args.context_k,
        "requested_passage_format": args.passage_format,
        "runtime_settings": {
            str(seed): {
                "keep_passage_num": (
                    runtime_configs[seed].get(
                        "keep_passage_num"
                    )
                ),
                "filter": (
                    runtime_configs[seed].get(
                        "use_passage_filter",
                        runtime_configs[seed].get("filter")
                    )
                ),
                "accumulate": (
                    runtime_configs[seed].get(
                        "accumulate"
                    )
                ),
                "top_passages_format": (
                    runtime_configs[seed].get(
                        "top_passages_format"
                    )
                )
            }
            for seed in SEEDS
        },
        "resolved_settings": {
            str(seed): settings
            for seed, settings in resolved_settings.items()
        },
        "analysis_type": ANALYSIS_TYPE,
        "comparison_unit": "exact_passage_text",
        "filtering_unit": (
            "document_id"
            if USE_TRAJECTORY
            else "exact_passage_text"
        ),
        "filtering_source": (
            "recorded_trajectory"
            if USE_TRAJECTORY
            else "reconstructed_from_saved_passages"
        ),
        "passage_format": PASSAGE_FORMAT,
        "passage_text_source": (
            "lucene_raw_contents"
            if USE_TRAJECTORY
            else "saved_candidate_passage_text"
        ),
        "passage_text_preprocessing": "none_applied_by_analysis",
        "passage_text_equivalence_verified": False,
        "trajectory_validation": USE_TRAJECTORY,
        "lucene_index_path": (
            str(args.lucene_index)
            if USE_TRAJECTORY
            and args.lucene_index is not None
            else None
        ),
        "lucene_index_name": (
            args.index_name
            if USE_TRAJECTORY
            and args.lucene_index is None
            else None
        ),
        "passage_cache": passage_cache_info,
        "experiment_dir": str(OUT),
        "collection_config_path": str(CONFIG_PATH),
        "runs_dir": str(RUNS),
        "qrels_path": str(QRELS_PATH),
        "output_dir": str(SAVE),
        "source_files": source_files,
        "aggregation": {
            "first": "mean_across_seeds_per_query_round",
            "second": "mean_across_queries_per_round",
            "standard_deviation": (
                "sample_std_across_query_means"
            ),
            "pooled_rejection_rate": (
                "total_rejected_divided_by_total_inspected"
            )
        },
        "metric_definitions": {
            "available_candidates": (
                "Number of saved candidate passages or IDs"
            ),
            "inspected_candidates": (
                "Number of candidates examined during selection"
            ),
            "accepted_passages": (
                "Number of accepted context passages"
            ),
            "blacklist_rejections": (
                "Rejections caused by existing blacklist entries"
            ),
            "new_blacklist_additions": (
                "Rejections caused by earlier raw top-k history"
            ),
            "total_rejected": (
                "Blacklist rejections plus new blacklist additions"
            ),
            "rejection_rate": (
                "Rejected candidates divided by inspected candidates"
            ),
            "blacklist_size": (
                "Number of unique blacklisted identifiers "
                "in the filtering unit"
            ),
            "unique_accepted_passages": (
                "Number of distinct accepted passage texts"
            ),
            "replacement_candidates": (
                "Number of inspected candidates beyond initial top-k"
            ),
            "incomplete_context": (
                "Indicator that fewer than context_k "
                "passages were accepted"
            ),
            "candidate_exhausted": (
                "Indicator that saved candidates were exhausted "
                "before filling the context"
            ),
            "duplicate_accepted_passages": (
                "Accepted passage count minus distinct text count"
            ),
            "raw_top_k_history_overlap": (
                "Distinct passage texts shared between current "
                "and preceding raw top-k candidate lists"
            ),
            "repeated_previous_context": (
                "Distinct accepted passage texts present "
                "in the preceding context"
            ),
            "repeated_historical_context": (
                "Distinct accepted passage texts present "
                "in any earlier context"
            ),
            "new_context_passages": (
                "Distinct accepted passage texts absent "
                "from all earlier contexts"
            ),
            "context_repetition_rate": (
                "Historically repeated distinct passage texts "
                "divided by unique accepted passage texts"
            )
        },
        "summary": {
            "judged_queries": len(query_ids),
            "experimental_runs": len(SEEDS),
            "generation_rounds": len(GENERATION_ROUNDS),
            "observations": len(results),
            "query_level_observations": len(query_means)
        }
    }

    if USE_TRAJECTORY:

        analysis_config["metric_definitions"].update({
            "unique_accepted_docids": (
                "Number of distinct accepted document IDs"
            ),
            "duplicate_accepted_docids": (
                "Accepted ID count minus distinct ID count"
            ),
            "raw_top_k_history_overlap_docids": (
                "Distinct IDs shared between current "
                "and preceding raw top-k lists"
            ),
            "repeated_previous_context_docids": (
                "Distinct accepted IDs present "
                "in the preceding context"
            ),
            "repeated_historical_context_docids": (
                "Distinct accepted IDs present "
                "in any earlier context"
            ),
            "new_context_docids": (
                "Distinct accepted IDs absent "
                "from all earlier contexts"
            ),
            "context_repetition_rate_docids": (
                "Historically repeated distinct IDs "
                "divided by unique accepted IDs"
            ),
            "blacklist_size_text": (
                "Number of distinct recovered passage texts "
                "represented by blacklisted document IDs"
            )
        })

    with (SAVE / "config.json").open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            analysis_config,
            f,
            indent=4
        )

    print("\nMean per query")
    print(summary.round(4).T.to_string())

    print("\nStandard deviation across queries")
    print(std.round(4).T.to_string())

    print("\nTotal counts across seeds")
    print(totals.round(4).T.to_string())

    print("\nFilter-affected contexts (%)")
    print(affected.round(2))

    print("\nDiagnostics")
    print(diagnostics.round(4).T.to_string())

    print("\nSummary")
    print("Dataset:", DATASET)
    print("Model:", MODEL)
    print("Condition:", CONDITION)
    print("Filtering enabled:", FILTER_ENABLED)
    print("Accumulation enabled:", ACCUMULATE)
    print("Passage format:", PASSAGE_FORMAT)
    print("Analysis type:", ANALYSIS_TYPE)
    print("Queries:", len(query_ids))
    print("Seeds:", len(SEEDS))
    print("Generation rounds:", len(GENERATION_ROUNDS))
    print("Observations:", len(results))
    print("Query-level observations:", len(query_means))

    if USE_TRAJECTORY:
        print("Trajectory validation: PASSED")

    print("\nSaved to:", SAVE)
    print("Document redundancy analysis completed")


if __name__ == "__main__":
    main()