import json
import os
import tempfile
from pathlib import Path

import pytest

# Never put test conversations, results or preferences in the user's memory.
_temporary_memory = tempfile.TemporaryDirectory(prefix="ledgerai-tests-")
os.environ["LEDGER_MEMORY_DIR"] = _temporary_memory.name
os.environ["LEDGER_RATE_LIMIT"] = "1000"
os.environ["RAG_RERANK"] = "false"


def pytest_sessionfinish(session, exitstatus):
    import sys
    if "agent.memory" in sys.modules:
        sys.modules["agent.memory"].connection.close()
    _temporary_memory.cleanup()


def pytest_collection_modifyitems(config, items):
    for item in items:
        if "ollama" in item.keywords and os.getenv("LEDGER_RUN_OLLAMA") != "1":
            item.add_marker(pytest.mark.skip(reason="Set LEDGER_RUN_OLLAMA=1 to run real model integration"))
        elif "integration" in item.keywords and os.getenv("LEDGER_RUN_INTEGRATION") != "1":
            item.add_marker(pytest.mark.skip(reason="Set LEDGER_RUN_INTEGRATION=1 to run PostgreSQL integration"))


@pytest.fixture
def metadata():
    return json.loads((Path(__file__).parent / "fixtures/schema.json").read_text())


@pytest.fixture
def knowledge(metadata):
    from rag.knowledge_loader import load_approved_knowledge
    return load_approved_knowledge(metadata)


@pytest.fixture
def context(metadata, knowledge):
    from rag.documents import create_schema_documents, create_semantic_documents, create_glossary_documents
    from rag.chunking import chunk_document
    docs = create_schema_documents(metadata) + create_semantic_documents(knowledge) + create_glossary_documents(knowledge)
    chunks = [{"chunk_id": c["id"], "document_type": c["metadata"]["document_type"], "content": c["content"], "metadata": c["metadata"]} for c in map(chunk_document, docs)]
    return {"status": "retrieved", "knowledge_version": "test-version", "scope": {"tenant":"retail_demo", "group":"analyst", "version":"test-version"}, "tables": [m["table"] for m in metadata], "joins": [], "context_chunks": chunks}


@pytest.fixture
def planning(monkeypatch, metadata, context):
    import agent.planner as planner
    import rag.schema_linking as linking
    class Inspector:
        def get_columns(self, name, schema):
            return next(m["columns"] for m in metadata if m["table"] == f"{schema}.{name}")
        def get_foreign_keys(self, name, schema):
            return next(m["foreign_keys"] for m in metadata if m["table"] == f"{schema}.{name}")
        def get_pk_constraint(self, name, schema):
            return {"constrained_columns": next(m["primary_key"] for m in metadata if m["table"] == f"{schema}.{name}")}
        def get_unique_constraints(self, name, schema):
            return []
    monkeypatch.setattr(planner, "inspect", lambda engine: Inspector())
    monkeypatch.setattr(planner, "checked_scope", lambda ctx: ctx["scope"])
    monkeypatch.setattr(planner, "fetch_rule_chunks", lambda *args, **kwargs: [c for c in context["context_chunks"] if c["document_type"] == "semantic_layer"])
    monkeypatch.setattr(planner, "load_count_rules", lambda *args: {c["metadata"]["semantic_rule"]["id"]: c["metadata"]["semantic_rule"] for c in context["context_chunks"] if c["document_type"] == "semantic_layer"})
    monkeypatch.setattr(linking, "fetch_schema_chunks", lambda scope: [c for c in context["context_chunks"] if c["document_type"] == "schema"])
    return planner
