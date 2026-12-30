import json

from sqlalchemy import text

from rag.retrieval_store import (
    engine,
    get_active_scope,
    normalize_row
)


def load_catalog(scope):

    with engine.connect() as conn:

        rows = conn.execute(
            text("""
                SELECT chunk_id, document_type,
                       content, metadata
                FROM knowledge.chunks
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
                ORDER BY document_type, chunk_id
            """),
            scope
        ).mappings().all()

    return [normalize_row(row) for row in rows]


if __name__ == "__main__":

    scope = get_active_scope()

    catalog = load_catalog(scope)

    for chunk in catalog:

        print("\nDocument ID:",
              chunk["metadata"]["document_id"])

        print("Type:", chunk["document_type"])

        print("Content:", chunk["content"])