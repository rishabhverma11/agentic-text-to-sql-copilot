CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS knowledge;


CREATE TABLE IF NOT EXISTS knowledge.versions (

    tenant_id TEXT NOT NULL,
    access_group TEXT NOT NULL,
    version TEXT NOT NULL,

    embedding_model TEXT NOT NULL,

    status TEXT NOT NULL
        CHECK (status IN (
            'staging',
            'dense_ready',
            'published'
        )),

    chunk_count INTEGER NOT NULL,

    created_at TIMESTAMPTZ DEFAULT now(),

    PRIMARY KEY (tenant_id, access_group, version)
);


CREATE TABLE IF NOT EXISTS knowledge.chunks (

    tenant_id TEXT NOT NULL,
    access_group TEXT NOT NULL,
    version TEXT NOT NULL,

    chunk_id TEXT NOT NULL,

    document_type TEXT NOT NULL,

    content TEXT NOT NULL,

    metadata JSONB NOT NULL,

    content_hash TEXT NOT NULL,

    embedding_model TEXT NOT NULL,

    embedding VECTOR(768) NOT NULL,

    PRIMARY KEY (
        tenant_id,
        access_group,
        version,
        chunk_id
    ),

    FOREIGN KEY (
        tenant_id,
        access_group,
        version
    ) REFERENCES knowledge.versions (
        tenant_id,
        access_group,
        version
    )
);


CREATE INDEX IF NOT EXISTS knowledge_hnsw_index

ON knowledge.chunks

USING hnsw (embedding vector_cosine_ops)

WITH (
    m = 16,
    ef_construction = 64
);


CREATE INDEX IF NOT EXISTS knowledge_embedding_cache

ON knowledge.chunks (
    tenant_id,
    access_group,
    embedding_model,
    content_hash
);



GRANT USAGE ON SCHEMA knowledge
TO ledger_ingest, ledger_search;


GRANT SELECT, INSERT, UPDATE
ON ALL TABLES IN SCHEMA knowledge
TO ledger_ingest;


GRANT SELECT
ON ALL TABLES IN SCHEMA knowledge
TO ledger_search;


ALTER ROLE ledger_search
SET default_transaction_read_only = on;