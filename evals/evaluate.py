import json
from datetime import datetime, timezone

from pathlib import Path
from time import perf_counter
from statistics import mean
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from rag.retrieval_store import (
    get_active_scope,
    dense_search,
    sparse_search,
    fetch_chunks,
    fetch_rule_chunks
)

from rag.ranking import (
    reciprocal_rank_fusion,
    rerank
)

from rag.schema_linking import link_schema

from evals.catalog import load_catalog

from evals.metrics import (
    ranking_metrics,
    table_metrics,
    join_exact_match
)


ROOT = Path(__file__).resolve().parent

TOP_K = 5
CANDIDATE_K = 10


def timed(function, *args):

    start = perf_counter()

    result = function(*args)

    elapsed_ms = (perf_counter() - start) * 1000

    return result, elapsed_ms


def evaluate_question(case, scope, doc_map):

    question = case["question"]

    # 1. Run dense and sparse retrieval in parallel
    hybrid_start = perf_counter()

    with ThreadPoolExecutor(max_workers=2) as executor:

        dense_future = executor.submit(
            timed, dense_search,
            question, scope, CANDIDATE_K
        )

        sparse_future = executor.submit(
            timed, sparse_search,
            question, scope, CANDIDATE_K
        )

        dense_ids, dense_ms = dense_future.result()
        sparse_ids, sparse_ms = sparse_future.result()

    hybrid_ms = (perf_counter() - hybrid_start) * 1000

    # Check that every returned chunk belongs to this scope
    for chunk_id in set(dense_ids + sparse_ids):

        if chunk_id not in doc_map:
            raise RuntimeError("Unexpected retrieval chunk ID.")

    # 2. Execute RRF
    rrf_ids, rrf_ms = timed(
        reciprocal_rank_fusion,
        dense_ids,
        sparse_ids
    )

    shortlist = rrf_ids[:CANDIDATE_K]

    # 3. Fetch original chunk content
    chunks, fetch_ms = timed(
        fetch_chunks, shortlist, scope
    )

    chunk_map = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    ordered_chunks = [
        chunk_map[chunk_id]
        for chunk_id in shortlist
    ]

    # 4. Execute Ollama reranking
    (best_chunks, method), rerank_ms = timed(
        rerank, question, ordered_chunks, TOP_K
    )

    reranked_ids = [
        chunk["chunk_id"]
        for chunk in best_chunks
    ]

    # 5. Prepare all four retrieval strategies
    strategies = {
        "dense": (dense_ids, dense_ms),
        "sparse": (sparse_ids, sparse_ms),
        "rrf": (rrf_ids, hybrid_ms + rrf_ms),
        "rrf_rerank": (
            reranked_ids,
            hybrid_ms + rrf_ms + fetch_ms + rerank_ms
        )
    }

    results = {}

    # 6. Calculate retrieval metrics
    for name, (chunk_ids, latency) in strategies.items():

        document_ids = [
            doc_map[chunk_id]
            for chunk_id in chunk_ids
        ]

        scores = ranking_metrics(
            document_ids,
            case["expected_documents"],
            TOP_K
        )

        scores["latency_ms"] = latency
        scores["retrieved_documents"] = list(
            dict.fromkeys(document_ids)
        )[:TOP_K]

        scores["missing_documents"] = sorted(
            set(case["expected_documents"])
            - set(scores["retrieved_documents"])
        )

        expected_semantics = {i for i in case["expected_documents"] if i.startswith("semantic:")}
        scores["semantic_rule_recall_at_k"] = len(expected_semantics.intersection(scores["retrieved_documents"])) / len(expected_semantics) if expected_semantics else None

        results[name] = scores

    # 7. Evaluate final schema linking
    linked_schema, schema_ms = timed(
        link_schema, best_chunks, scope
    )

    schema_scores = table_metrics(
        linked_schema["tables"],
        case["expected_tables"]
    )

    schema_scores["join_exact_match"] = join_exact_match(
        linked_schema["joins"],
        case["expected_joins"]
    )

    schema_scores["actual_tables"] = linked_schema["tables"]
    schema_scores["actual_joins"] = linked_schema["joins"]
    schema_scores["latency_ms"] = schema_ms
    expected_semantics = {i for i in case["expected_documents"] if i.startswith("semantic:")}
    enriched = fetch_rule_chunks(scope, tables=linked_schema["tables"])
    available_semantics = {c["metadata"]["document_id"] for c in best_chunks + enriched}
    schema_scores["enriched_semantic_rule_recall"] = len(expected_semantics & available_semantics)/len(expected_semantics) if expected_semantics else None

    return {
        "question_id": case["id"],
        "strategies": results,
        "schema": schema_scores,
        "rerank_method": method
    }


def run_evaluation():

    # Load one fixed knowledge snapshot
    scope = get_active_scope()

    catalog = load_catalog(scope)

    doc_map = {
        chunk["chunk_id"]: chunk["metadata"]["document_id"]
        for chunk in catalog
    }

    dataset = json.loads(
        (ROOT / "golden_dataset.json").read_text(
            encoding="utf-8"
        )
    )

    # Validate golden dataset before evaluation
    available_ids = set(doc_map.values())

    for case in dataset:

        missing = (
            set(case["expected_documents"])
            - available_ids
        )

        if missing:
            raise ValueError(
                f"{case['id']} has unknown document IDs: "
                f"{sorted(missing)}"
            )

    reports = []

    for case in dataset:

        print(f"Evaluating {case['id']}...")

        result = evaluate_question(
            case, scope, doc_map
        )

        reports.append(result)

        print("Reranking method:", result["rerank_method"])

    # Aggregate retrieval metrics
    summary = {}

    for strategy in ["dense", "sparse", "rrf", "rrf_rerank"]:

        rows = [
            report["strategies"][strategy]
            for report in reports
        ]

        summary[strategy] = {
            "precision_at_5": mean(
                row["precision_at_k"] for row in rows
            ),
            "recall_at_5": mean(
                row["recall_at_k"] for row in rows
            ),
            "mrr_at_5": mean(
                row["rr_at_k"] for row in rows
            ),
            "ndcg_at_5": mean(
                row["ndcg_at_k"] for row in rows
            ),
            "avg_latency_ms": mean(
                row["latency_ms"] for row in rows
            )
        }
        semantic_scores = [r["semantic_rule_recall_at_k"] for r in rows if r["semantic_rule_recall_at_k"] is not None]
        summary[strategy]["semantic_rule_recall_at_5"] = mean(semantic_scores) if semantic_scores else None

    schema_summary = {
        "table_precision": mean(
            r["schema"]["table_precision"]
            for r in reports
        ),
        "table_recall": mean(
            r["schema"]["table_recall"]
            for r in reports
        ),
        "table_exact_match_rate": mean(
            r["schema"]["table_exact_match"]
            for r in reports
        ),
        "join_exact_match_rate": mean(
            r["schema"]["join_exact_match"]
            for r in reports
        )
    }

    final_report = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": scope,
        "total_questions": len(dataset),
        "retrieval_summary": summary,
        "schema_summary": schema_summary,
        "rerank_methods": dict(Counter(
            r["rerank_method"] for r in reports
        )),
        "details": reports
    }

    output = ROOT / "results.json"

    output.write_text(
        json.dumps(final_report, indent=2),
        encoding="utf-8"
    )

    print("\nEvaluation completed.")

    print(json.dumps(summary, indent=2))

    print("\nSchema evaluation:")
    print(json.dumps(schema_summary, indent=2))

    print("\nReport saved to:", output)


if __name__ == "__main__":
    run_evaluation()
