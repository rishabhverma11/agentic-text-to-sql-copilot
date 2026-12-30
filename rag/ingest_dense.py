from agent.settings import database_engine
import os
import json
import hashlib

from sqlalchemy import create_engine, text, bindparam

from rag.chunking import build_chunks
from rag.embeddings import (
    generate_embeddings,
    get_model_key
)


BATCH_SIZE = 32

engine = database_engine(os.environ["KNOWLEDGE_WRITE_URL"])


def create_version(chunks, model_key):

    manifest = json.dumps(
        {
            "model": model_key,
            "chunks": sorted(
                chunks,
                key=lambda chunk: chunk["id"]
            )
        },
        sort_keys=True,
        default=str
    )

    return hashlib.sha256(
        manifest.encode("utf-8")
    ).hexdigest()


def get_batch_vectors(
    connection,
    batch,
    tenant,
    group,
    model_key
):

    hashes = [
        chunk["metadata"]["content_hash"]
        for chunk in batch
    ]

    query = text("""
        SELECT DISTINCT ON (content_hash)
            content_hash,
            CAST(embedding AS text) AS vector
        FROM knowledge.chunks
        WHERE tenant_id = :tenant
          AND access_group = :group
          AND embedding_model = :model
          AND content_hash IN :hashes
        ORDER BY content_hash
    """).bindparams(
        bindparam("hashes", expanding=True)
    )

    rows = connection.execute(
        query,
        {
            "tenant": tenant,
            "group": group,
            "model": model_key,
            "hashes": hashes
        }
    ).mappings().all()

    cache = {
        row["content_hash"]: row["vector"]
        for row in rows
    }

    missing = {
        chunk["metadata"]["content_hash"]:
            chunk["content"]
        for chunk in batch
        if chunk["metadata"]["content_hash"] not in cache
    }

    if missing:

        vectors = generate_embeddings(
            list(missing.values())
        )

        for content_hash, vector in zip(
            missing.keys(),
            vectors,
            strict=True
        ):

            cache[content_hash] = json.dumps(vector)

    return cache

def ingest_dense():

    chunks = list(build_chunks())

    if not chunks:
        raise ValueError("No knowledge chunks")

    tenant = chunks[0]["metadata"]["tenant_id"]

    group = chunks[0]["metadata"]["access_group"]

    if any(
        chunk["metadata"]["tenant_id"] != tenant
        or chunk["metadata"]["access_group"] != group
        for chunk in chunks
    ):

        raise ValueError("Mixed knowledge access scopes")

    model_key = get_model_key()

    version = create_version(chunks, model_key)

    with engine.begin() as connection:

        # Prevent concurrent ingestion for this scope
        connection.execute(
            text("""
                SELECT pg_advisory_xact_lock(
                    hashtextextended(:scope, 0)
                )
            """),
            {"scope": f"{tenant}:{group}"}
        )

        params = {
            "tenant": tenant,
            "group": group,
            "version": version,
            "model": model_key,
            "count": len(chunks)
        }

        result = connection.execute(
            text("""
                INSERT INTO knowledge.versions (
                    tenant_id,
                    access_group,
                    version,
                    embedding_model,
                    status,
                    chunk_count
                )
                VALUES (
                    :tenant, :group, :version,
                    :model, 'staging', :count
                )
                ON CONFLICT DO NOTHING
            """),
            params
        )

        if result.rowcount == 0:

            print("Knowledge version already exists:", version)

            return version

        for start in range(
            0, len(chunks), BATCH_SIZE
        ):

            batch = chunks[start:start + BATCH_SIZE]

            cache = get_batch_vectors(
                connection,
                batch,
                tenant,
                group,
                model_key
            )

            rows = []

            for chunk in batch:

                metadata = {
                    **chunk["metadata"],
                    "knowledge_version": version
                }

                rows.append({
                    "tenant": tenant,
                    "group": group,
                    "version": version,
                    "chunk_id": chunk["id"],
                    "document_type": metadata["document_type"],
                    "content": chunk["content"],
                    "metadata": json.dumps(metadata, default=str),
                    "content_hash": metadata["content_hash"],
                    "model": model_key,
                    "embedding": cache[metadata["content_hash"]]
                })

            connection.execute(
                text("""
                    INSERT INTO knowledge.chunks (
                        tenant_id, access_group, version,
                        chunk_id, document_type, content,
                        metadata, content_hash,
                        embedding_model, embedding
                    )
                    VALUES (
                        :tenant, :group, :version,
                        :chunk_id, :document_type, :content,
                        CAST(:metadata AS jsonb),
                        :content_hash, :model,
                        CAST(:embedding AS vector)
                    )
                """),
                rows
            )

            print(f"Stored batch of {len(batch)} chunks")

        connection.execute(
            text("""
                UPDATE knowledge.versions
                SET status = 'dense_ready'
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
            """),
            params
        )

    print("Dense ingestion complete")

    print("Knowledge version:", version)

    return version


if __name__ == "__main__":

    ingest_dense()