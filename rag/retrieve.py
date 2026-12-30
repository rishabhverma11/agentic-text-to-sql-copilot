import os
import json

from concurrent.futures import ThreadPoolExecutor

from rag.retrieval_store import (
    get_active_scope,
    dense_search,
    sparse_search,
    fetch_chunks
)

from rag.ranking import (
    reciprocal_rank_fusion,
    rerank
)

from rag.schema_linking import link_schema
from agent.observability import measured
from contextvars import copy_context


def retrieve(question, owner=None):

    question = question.strip()

    if not question or len(question) > 2000:
        raise ValueError("Invalid question.")

    # 1. Resolve authorized knowledge version
    scope = get_active_scope(owner["tenant"], owner["group"]) if owner else get_active_scope()

    # 2. Run dense and sparse retrieval in parallel
    with ThreadPoolExecutor(max_workers=2) as executor:

        dense_future = executor.submit(
            copy_context().run, measured, "dense_retrieval", dense_search, question, scope
        )

        sparse_future = executor.submit(
            copy_context().run, measured, "sparse_retrieval", sparse_search, question, scope
        )

        dense_ids = dense_future.result()
        sparse_ids = sparse_future.result()

    # 3. Combine results using RRF
    ranked_ids = reciprocal_rank_fusion(
        dense_ids,
        sparse_ids
    )[:10]

    # 4. Fetch authorized chunk content
    chunks = fetch_chunks(ranked_ids, scope)

    chunk_map = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    ordered_chunks = [
        chunk_map[chunk_id]
        for chunk_id in ranked_ids
        if chunk_id in chunk_map
    ]

    if not ordered_chunks:
        return {
            "status": "no_matches",
            "question": question,
            "knowledge_version": scope["version"],
            "scope": scope,
            "context_chunks": []
        }

    # 5. Rerank the top candidates
    best_chunks, rerank_method = measured(
        "reranking", rerank, question,
        ordered_chunks,
        top_k=5
    )

    # 6. Discover schema and foreign-key relationships
    linked_schema = link_schema(
        best_chunks,
        scope
    )

    # 7. Combine business knowledge and table schemas
    final_chunks = {
        chunk["chunk_id"]: chunk
        for chunk in best_chunks
    }

    for chunk in linked_schema["schema_chunks"]:

        final_chunks.setdefault(
            chunk["chunk_id"],
            chunk
        )

    # 8. Return structured RAG context
    return {
        "status": "retrieved",
        "question": question,
        "knowledge_version": scope["version"],
            "scope": scope,
        "tables": linked_schema["tables"],
        "joins": linked_schema["joins"],
        "missing_tables": linked_schema["missing_tables"],
        "unresolved_paths": linked_schema["unresolved_paths"],
        "context_chunks": list(final_chunks.values()),
        "rerank_method": rerank_method,
        "retrieval_stats": {
            "dense_results": len(dense_ids),
            "sparse_results": len(sparse_ids),
            "rrf_results": len(ranked_ids),
            "selected_results": len(best_chunks),
            "reranking_enabled": os.getenv(
                "RAG_RERANK", "true"
            ).lower() == "true"
        }
    }


if __name__ == "__main__":

    question = input("Enter your question: ")

    result = retrieve(question)

    print(json.dumps(
        result,
        indent=2,
        default=str
    ))