import os
import json

from sqlalchemy import create_engine, text

from rag.sparse_store import (
    create_index,
    index_batch,
    verify_index
)


engine = create_engine(
    os.environ["KNOWLEDGE_WRITE_URL"]
)

TENANT_ID = os.getenv("LEDGER_TENANT", "retail_demo")
ACCESS_GROUP = os.getenv("LEDGER_ACCESS_GROUP", "analyst")

BATCH_SIZE = 32


def ingest_sparse():

    create_index()

    with engine.begin() as conn:

        # Prevent concurrent ingestion for the same scope
        conn.execute(
            text("""
                SELECT pg_advisory_xact_lock(
                    hashtextextended(:scope, 0)
                )
            """),
            {"scope": f"{TENANT_ID}:{ACCESS_GROUP}"}
        )

        scope = {
            "tenant": TENANT_ID,
            "group": ACCESS_GROUP
        }

        # Find the latest dense knowledge version
        version_row = conn.execute(
            text("""
                SELECT version, chunk_count
                FROM knowledge.versions
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND status IN ('dense_ready', 'published')
                ORDER BY created_at DESC, version DESC
                LIMIT 1
            """),
            scope
        ).mappings().first()

        if not version_row:
            raise RuntimeError("Run dense ingestion first.")

        version = version_row["version"]
        expected_count = version_row["chunk_count"]

        scope["version"] = version

        last_id = ""
        indexed_count = 0

        # Read chunks in batches
        while True:

            rows = conn.execute(
                text("""
                    SELECT chunk_id, content,
                           document_type, metadata
                    FROM knowledge.chunks
                    WHERE tenant_id = :tenant
                      AND access_group = :group
                      AND version = :version
                      AND chunk_id > :last_id
                    ORDER BY chunk_id
                    LIMIT :batch_size
                """),
                {
                    **scope,
                    "last_id": last_id,
                    "batch_size": BATCH_SIZE
                }
            ).mappings().all()

            if not rows:
                break

            chunks = []

            for row in rows:

                metadata = row["metadata"]

                if isinstance(metadata, str):
                    metadata = json.loads(metadata)

                chunks.append({
                    "chunk_id": row["chunk_id"],
                    "content": row["content"],
                    "document_type": row["document_type"],
                    "tables": metadata.get("tables", []),
                    "tenant_id": TENANT_ID,
                    "access_group": ACCESS_GROUP,
                    "version": version
                })

            index_batch(chunks)

            indexed_count += len(chunks)
            last_id = rows[-1]["chunk_id"]

            print(f"Indexed {indexed_count} chunks")

        # Verify ingestion
        actual_count = verify_index(
            TENANT_ID,
            ACCESS_GROUP,
            version
        )

        if not (
            expected_count == indexed_count == actual_count
        ):
            raise RuntimeError("Chunk count mismatch.")

        # Mark version as published
        conn.execute(
            text("""
                UPDATE knowledge.versions
                SET status = 'published'
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
            """),
            scope
        )

        # Update active version
        conn.execute(
            text("""
                INSERT INTO knowledge.active_versions
                    (tenant_id, access_group, version)
                VALUES (:tenant, :group, :version)
                ON CONFLICT (tenant_id, access_group)
                DO UPDATE SET version = EXCLUDED.version
            """),
            scope
        )

    print("Sparse ingestion completed.")
    print("Knowledge version published.")


if __name__ == "__main__":
    ingest_sparse()