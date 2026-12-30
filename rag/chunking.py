import hashlib
import json

from collections import Counter

from rag.documents import build_documents


def chunk_document(document):

    content = document["content"]

    metadata = document["metadata"]

    if not content.strip():

        raise ValueError(
            f"Empty document: {document['id']}"
        )

    # Generate a stable chunk ID
    identity = (
        f"{metadata['tenant_id']}|"
        f"{document['id']}|0"
    )

    chunk_id = hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()

    # Detect changes in document content
    content_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    # Enrich existing metadata
    chunk_metadata = {
        **metadata,

        "document_id": document["id"],

        "chunk_id": chunk_id,

        "chunk_index": 0,

        "chunking_strategy": "structure_aware",

        "content_hash": content_hash,

        "character_count": len(content)
    }

    return {
        "id": chunk_id,
        "content": content,
        "metadata": chunk_metadata
    }


def build_chunks():

    documents = build_documents()

    for document in documents:

        yield chunk_document(document)


if __name__ == "__main__":

    chunks = list(build_chunks())

    print(f"Total chunks: {len(chunks)}")

    counts = Counter(
        chunk["metadata"]["document_type"]
        for chunk in chunks
    )

    print("Chunks by type:", dict(counts))

    for chunk in chunks:

        print(
            json.dumps(
                chunk,
                indent=2,
                default=str
            )
        )