import httpx
import pytest

from rag.ranking import reciprocal_rank_fusion, rerank
from rag.sparse_store import validate_corpus
from evals.metrics import ranking_metrics


def test_rrf_deduplicates_and_metrics_use_unique_results():
    assert reciprocal_rank_fusion(["a","a","b"],["b","c"])[0] == "b"
    result = ranking_metrics(["a","a","b"],["a","c"],k=2)
    assert result["precision_at_k"] == 0.5
    assert result["recall_at_k"] == 0.5
    assert result["rr_at_k"] == 1


def test_optional_reranking_timeout_preserves_rrf(monkeypatch):
    monkeypatch.setenv("RAG_RERANK","true")
    def fail(*args,**kwargs):
        raise httpx.ReadTimeout("not exposed")
    monkeypatch.setattr("rag.ranking.httpx.post",fail)
    chunks = [{"chunk_id":"a","content":"Approved rule"},{"chunk_id":"b","content":"Schema"}]
    actual, method = rerank("Metric",chunks,top_k=1)
    assert actual == chunks[:1] and method == "rrf_fallback"


def test_publication_rejects_empty_sparse_content():
    with pytest.raises(ValueError):
        validate_corpus(["", "schema text"])


def test_changed_or_cross_scope_context_fails(monkeypatch):
    from rag.retrieval_store import checked_scope
    monkeypatch.setattr("rag.retrieval_store.get_active_scope",lambda *a:{"tenant":"other","group":"analyst","version":"v2"})
    with pytest.raises(ValueError,match="Knowledge changed"):
        checked_scope({"scope":{"tenant":"retail_demo","group":"analyst","version":"v1"},"knowledge_version":"v1"})
