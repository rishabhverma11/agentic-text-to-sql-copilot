import os
import json
import httpx

from pathlib import Path
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

OPENSEARCH_URL = os.getenv("OPENSEARCH_URL")
INDEX_NAME = "ledger-rag-chunks-v1"


def create_index():

    url = f"{OPENSEARCH_URL}/{INDEX_NAME}"

    response = httpx.head(url)

    if response.status_code == 200:
        print("Index already exists.")
        return

    if response.status_code != 404:
        response.raise_for_status()

    mapping = {
        "settings": {
            "number_of_shards": 1,
            "number_of_replicas": 0
        },
        "mappings": {
            "dynamic": "strict",
            "properties": {
                "chunk_id": {"type": "keyword"},
                "tenant_id": {"type": "keyword"},
                "access_group": {"type": "keyword"},
                "version": {"type": "keyword"},
                "document_type": {"type": "keyword"},
                "tables": {"type": "keyword"},
                "content": {
                    "type": "text",
                    "analyzer": "standard",
                    "similarity": "BM25"
                }
            }
        }
    }

    response = httpx.put(
        url,
        json=mapping,
        timeout=60
    )

    response.raise_for_status()

    print("OpenSearch index created.")

def index_batch(chunks):

    lines = []

    for chunk in chunks:

        document_id = (
            f"{chunk['tenant_id']}:"
            f"{chunk['access_group']}:"
            f"{chunk['version']}:"
            f"{chunk['chunk_id']}"
        )

        action = {
            "index": {
                "_index": INDEX_NAME,
                "_id": document_id
            }
        }

        lines.append(json.dumps(action))
        lines.append(json.dumps(chunk))

    body = "\n".join(lines) + "\n"

    response = httpx.post(
        f"{OPENSEARCH_URL}/_bulk",
        content=body,
        headers={
            "Content-Type": "application/x-ndjson"
        },
        timeout=60
    )

    response.raise_for_status()

    if response.json()["errors"]:
        raise RuntimeError("Bulk indexing failed.")

def verify_index(tenant_id, access_group, version):

    response = httpx.post(
        f"{OPENSEARCH_URL}/{INDEX_NAME}/_refresh",
        timeout=60
    )

    response.raise_for_status()

    response = httpx.post(
        f"{OPENSEARCH_URL}/{INDEX_NAME}/_count",
        json={
            "query": {
                "bool": {
                    "filter": [
                        {"term": {"tenant_id": tenant_id}},
                        {"term": {"access_group": access_group}},
                        {"term": {"version": version}}
                    ]
                }
            }
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if result["_shards"]["failed"]:
        raise RuntimeError("OpenSearch shard failure.")

    return result["count"]