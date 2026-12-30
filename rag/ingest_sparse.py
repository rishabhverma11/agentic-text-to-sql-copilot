from agent.settings import database_engine
"""Validate BM25 corpus and atomically publish; no external sparse service."""
import argparse
import os
from sqlalchemy import create_engine, text
from agent.settings import ROOT
from rag.sparse_store import validate_corpus

engine = database_engine(os.environ["KNOWLEDGE_WRITE_URL"])


def ingest_sparse(version=None):
    scope = {"tenant": os.getenv("LEDGER_TENANT", "retail_demo"), "group": os.getenv("LEDGER_ACCESS_GROUP", "analyst")}
    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:scope,0))"), {"scope": f"{scope['tenant']}:{scope['group']}"})
        row = conn.execute(text("""
            SELECT version,chunk_count FROM knowledge.versions
            WHERE tenant_id=:tenant AND access_group=:group
              AND status IN ('dense_ready','published')
              AND (CAST(:requested AS text) IS NULL OR version=CAST(:requested AS text))
            ORDER BY created_at DESC,version DESC LIMIT 1
        """), {**scope, "requested": version}).mappings().first()
        if not row:
            raise RuntimeError("Run approved dense ingestion first.")
        scope["version"] = row["version"]
        contents = conn.execute(text("""
            SELECT content FROM knowledge.chunks
            WHERE tenant_id=:tenant AND access_group=:group AND version=:version
            ORDER BY chunk_id LIMIT 10001
        """), scope).scalars().all()
        if len(contents) > 10000:
            raise ValueError("Python BM25 local corpus limit exceeded.")
        if validate_corpus(contents) != row["chunk_count"]:
            raise RuntimeError("Dense and sparse chunk counts disagree.")
        conn.execute(text("UPDATE knowledge.versions SET status='published' WHERE tenant_id=:tenant AND access_group=:group AND version=:version"), scope)
        conn.execute(text("""
            INSERT INTO knowledge.active_versions(tenant_id,access_group,version)
            VALUES(:tenant,:group,:version) ON CONFLICT(tenant_id,access_group)
            DO UPDATE SET version=excluded.version
        """), scope)
    print("BM25 corpus validated; knowledge version published:", scope["version"])
    return scope["version"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--version")
    ingest_sparse(parser.parse_args().version)
