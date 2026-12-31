"""Regression checks for the glossary hallucination example in AI_USAGE.md."""
import pytest

from rag.knowledge_generator import CandidateSuggestion, compile_suggestion
from rag.knowledge_validation import validate_knowledge


def test_unknown_city_filter_column_is_rejected(metadata, knowledge):
    draft = knowledge.model_copy(deep=True)
    rule = next(item for item in draft.semantic_layer if item.table == "retail.orders" and item.filters)
    rule.filters[0].column = "city"  # City belongs to customers, not orders.
    with pytest.raises(ValueError, match="Unknown filter: city"):
        validate_knowledge(draft, metadata)


def test_candidate_filters_come_from_observed_values(monkeypatch, metadata):
    from rag.candidates import build_candidates

    monkeypatch.setattr("rag.candidates.profile_table", lambda table: {
        "city": {"role": "categorical", "observed_values": ["Delhi", "Pune"]},
        "name": {"role": "sensitive"},
    })
    customers = next(table for table in metadata if table["table"] == "retail.customers")
    metrics, filters, profiles = build_candidates(customers)
    assert {item["value"] for item in filters.values()} == {"Delhi", "Pune"}
    assert all(item["column"] == "city" for item in filters.values())

    suggestion = CandidateSuggestion(candidate_id="m1", term="Customer count",
        definition="Count of customers", synonyms=[], filter_ids=["invented_city"], assumptions=[])
    assert compile_suggestion("retail.customers", profiles, metrics, filters, suggestion) is None

    suggestion.filter_ids = ["f1"]
    _, rule = compile_suggestion("retail.customers", profiles, metrics, filters, suggestion)
    assert rule["filters"] == [{"column": "city", "value": "Delhi"}]
