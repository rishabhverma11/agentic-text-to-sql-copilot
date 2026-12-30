# import os
# import json
# import httpx

# from sqlalchemy import create_engine, text, bindparam

# from rag.sparse_store import OPENSEARCH_URL, INDEX_NAME
# from rag.embeddings import generate_embeddings, get_model_key



# engine = create_engine(
#     os.environ["KNOWLEDGE_READ_URL"]
# )

# TENANT_ID = os.getenv("LEDGER_TENANT", "retail_demo")
# ACCESS_GROUP = os.getenv("LEDGER_ACCESS_GROUP", "analyst")


# def get_active_scope():

#     with engine.connect() as conn:

#         row = conn.execute(
#             text("""
#                 SELECT a.version, v.embedding_model
#                 FROM knowledge.active_versions a
#                 JOIN knowledge.versions v
#                   ON a.tenant_id = v.tenant_id
#                  AND a.access_group = v.access_group
#                  AND a.version = v.version
#                 WHERE a.tenant_id = :tenant
#                   AND a.access_group = :group
#                   AND v.status = 'published'
#             """),
#             {
#                 "tenant": TENANT_ID,
#                 "group": ACCESS_GROUP
#             }
#         ).mappings().first()

#     if not row:
#         raise RuntimeError("No published knowledge version.")

#     if row["embedding_model"] != get_model_key():
#         raise RuntimeError("Embedding model mismatch.")

#     return {
#         "tenant": TENANT_ID,
#         "group": ACCESS_GROUP,
#         "version": row["version"]
#     }


# def dense_search(question, scope, limit=10):

#     vector = generate_embeddings(
#         [question],
#         query=True
#     )[0]

#     with engine.begin() as conn:

#         conn.execute(
#             text("SET LOCAL statement_timeout = '5s'")
#         )

#         conn.execute(
#             text("SET LOCAL hnsw.ef_search = 100")
#         )

#         conn.execute(
#             text("SET LOCAL hnsw.iterative_scan = strict_order")
#         )

#         rows = conn.execute(
#             text("""
#                 SELECT chunk_id
#                 FROM knowledge.chunks
#                 WHERE tenant_id = :tenant
#                   AND access_group = :group
#                   AND version = :version
#                 ORDER BY embedding <=> CAST(:vector AS vector)
#                 LIMIT :limit
#             """),
#             {
#                 **scope,
#                 "vector": json.dumps(vector),
#                 "limit": limit
#             }
#         ).mappings().all()

#     return [row["chunk_id"] for row in rows]


# def sparse_search(question, scope, limit=10):

#     body = {
#         "size": limit,
#         "_source": ["chunk_id"],
#         "query": {
#             "bool": {
#                 "must": [
#                     {
#                         "match": {
#                             "content": question
#                         }
#                     }
#                 ],
#                 "filter": [
#                     {"term": {"tenant_id": scope["tenant"]}},
#                     {"term": {"access_group": scope["group"]}},
#                     {"term": {"version": scope["version"]}}
#                 ]
#             }
#         }
#     }

#     response = httpx.post(
#         f"{OPENSEARCH_URL}/{INDEX_NAME}/_search",
#         json=body,
#         timeout=15
#     )

#     response.raise_for_status()

#     result = response.json()

#     if result["timed_out"] or result["_shards"]["failed"]:
#         raise RuntimeError("Incomplete OpenSearch results.")

#     return [
#         hit["_source"]["chunk_id"]
#         for hit in result["hits"]["hits"]
#     ]


# def normalize_row(row):

#     chunk = dict(row)

#     if isinstance(chunk["metadata"], str):
#         chunk["metadata"] = json.loads(chunk["metadata"])

#     return chunk


# def fetch_chunks(chunk_ids, scope):

#     if not chunk_ids:
#         return []

#     query = text("""
#         SELECT chunk_id, document_type, content, metadata
#         FROM knowledge.chunks
#         WHERE tenant_id = :tenant
#           AND access_group = :group
#           AND version = :version
#           AND chunk_id IN :ids
#     """).bindparams(bindparam("ids", expanding=True))

#     with engine.connect() as conn:

#         rows = conn.execute(
#             query,
#             {
#                 **scope,
#                 "ids": chunk_ids
#             }
#         ).mappings().all()

#     return [normalize_row(row) for row in rows]


# def fetch_schema_chunks(scope):

#     with engine.connect() as conn:

#         rows = conn.execute(
#             text("""
#                 SELECT chunk_id, document_type,
#                        content, metadata
#                 FROM knowledge.chunks
#                 WHERE tenant_id = :tenant
#                   AND access_group = :group
#                   AND version = :version
#                   AND document_type = 'schema'
#             """),
#             scope
#         ).mappings().all()

#     return [normalize_row(row) for row in rows]


import os
import json
import re

from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv

from sqlalchemy import create_engine, text, bindparam
from rank_bm25 import BM25Okapi


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from rag.embeddings import generate_embeddings, get_model_key


engine = create_engine(
    os.environ["KNOWLEDGE_READ_URL"]
)

TENANT_ID = os.getenv("LEDGER_TENANT", "retail_demo")
ACCESS_GROUP = os.getenv("LEDGER_ACCESS_GROUP", "analyst")


# ------------------------------------------
# 1. Get active knowledge version
# ------------------------------------------

def get_active_scope():

    with engine.connect() as conn:

        row = conn.execute(
            text("""
                SELECT a.version, v.embedding_model
                FROM knowledge.active_versions a
                JOIN knowledge.versions v
                  ON a.tenant_id = v.tenant_id
                 AND a.access_group = v.access_group
                 AND a.version = v.version
                WHERE a.tenant_id = :tenant
                  AND a.access_group = :group
                  AND v.status = 'published'
            """),
            {
                "tenant": TENANT_ID,
                "group": ACCESS_GROUP
            }
        ).mappings().first()

    if not row:
        raise RuntimeError("No published knowledge version.")

    if row["embedding_model"] != get_model_key():
        raise RuntimeError("Embedding model mismatch.")

    return {
        "tenant": TENANT_ID,
        "group": ACCESS_GROUP,
        "version": row["version"]
    }


# ------------------------------------------
# 2. Dense retrieval
# ------------------------------------------

def dense_search(question, scope, limit=10):

    vector = generate_embeddings(
        [question],
        query=True
    )[0]

    with engine.begin() as conn:

        conn.execute(
            text("SET LOCAL statement_timeout = '5s'")
        )

        conn.execute(
            text("SET LOCAL hnsw.ef_search = 100")
        )

        conn.execute(
            text("SET LOCAL hnsw.iterative_scan = strict_order")
        )

        rows = conn.execute(
            text("""
                SELECT chunk_id
                FROM knowledge.chunks
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
                ORDER BY embedding <=> CAST(:vector AS vector)
                LIMIT :limit
            """),
            {
                **scope,
                "vector": json.dumps(vector),
                "limit": limit
            }
        ).mappings().all()

    return [row["chunk_id"] for row in rows]


# ------------------------------------------
# 3. BM25 tokenizer
# ------------------------------------------

def tokenize(content):

    return re.findall(
        r"[a-z0-9]+",
        content.lower()
    )


# ------------------------------------------
# 4. Load and cache BM25
# ------------------------------------------

@lru_cache(maxsize=8)
def load_bm25(tenant, group, version):

    with engine.connect() as conn:

        rows = conn.execute(
            text("""
                SELECT chunk_id, content
                FROM knowledge.chunks
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
                ORDER BY chunk_id
            """),
            {
                "tenant": tenant,
                "group": group,
                "version": version
            }
        ).mappings().all()

    if not rows:
        return None, [], []

    chunk_ids = [
        row["chunk_id"]
        for row in rows
    ]

    corpus = [
        tokenize(row["content"])
        for row in rows
    ]

    if not any(corpus):
        return None, [], []

    bm25 = BM25Okapi(corpus)

    return bm25, chunk_ids, corpus


# ------------------------------------------
# 5. Sparse retrieval using Python BM25
# ------------------------------------------

def sparse_search(question, scope, limit=10):

    if limit <= 0:
        return []

    bm25, chunk_ids, corpus = load_bm25(
        scope["tenant"],
        scope["group"],
        scope["version"]
    )

    if bm25 is None:
        return []

    query_tokens = tokenize(question)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    query_terms = set(query_tokens)

    matched_indices = [
        i for i, tokens in enumerate(corpus)
        if query_terms.intersection(tokens)
    ]

    ranked_indices = sorted(
        matched_indices,
        key=lambda i: (-scores[i], chunk_ids[i])
    )

    return [
        chunk_ids[i]
        for i in ranked_indices[:limit]
    ]


# ------------------------------------------
# 6. Normalize database rows
# ------------------------------------------

def normalize_row(row):

    chunk = dict(row)

    if isinstance(chunk["metadata"], str):
        chunk["metadata"] = json.loads(chunk["metadata"])

    return chunk


# ------------------------------------------
# 7. Fetch retrieved chunks
# ------------------------------------------

def fetch_chunks(chunk_ids, scope):

    if not chunk_ids:
        return []

    query = text("""
        SELECT chunk_id, document_type, content, metadata
        FROM knowledge.chunks
        WHERE tenant_id = :tenant
          AND access_group = :group
          AND version = :version
          AND chunk_id IN :ids
    """).bindparams(bindparam("ids", expanding=True))

    with engine.connect() as conn:

        rows = conn.execute(
            query,
            {
                **scope,
                "ids": chunk_ids
            }
        ).mappings().all()

    return [normalize_row(row) for row in rows]


# ------------------------------------------
# 8. Fetch schema chunks for schema linking
# ------------------------------------------

def fetch_schema_chunks(scope):

    with engine.connect() as conn:

        rows = conn.execute(
            text("""
                SELECT chunk_id, document_type,
                       content, metadata
                FROM knowledge.chunks
                WHERE tenant_id = :tenant
                  AND access_group = :group
                  AND version = :version
                  AND document_type = 'schema'
            """),
            scope
        ).mappings().all()

    return [normalize_row(row) for row in rows]