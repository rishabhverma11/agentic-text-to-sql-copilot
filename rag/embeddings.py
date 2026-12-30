import math
import os
from agent.settings import ROOT
from agent.http_client import request_json
import httpx


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")

EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text:latest")

DIMENSION = 768


def get_model_key():

    result = request_json("GET",
        f"{OLLAMA_URL}/api/tags",
        timeout=30
    )

    for model in result["models"]:

        if model["name"] == EMBED_MODEL:

            return (
                f"{EMBED_MODEL}@{model['digest']}"
                ":document-prefix-v1"
            )

    raise RuntimeError("Embedding model not found")


def generate_embeddings(texts, query=False):

    if not texts:
        return []

    prefix = (
        "search_query: "
        if query
        else "search_document: "
    )

    result = request_json("POST",

        f"{OLLAMA_URL}/api/embed",

        json={
            "model": EMBED_MODEL,

            "input": [
                prefix + text
                for text in texts
            ],

            "truncate": False
        },

        timeout=300
    )

    embeddings = result["embeddings"]

    if len(embeddings) != len(texts):

        raise ValueError(
            "Embedding count does not match input count"
        )

    for vector in embeddings:

        if len(vector) != DIMENSION:

            raise ValueError(
                "Invalid embedding dimension"
            )

        if not all(math.isfinite(x) for x in vector):

            raise ValueError("Invalid embedding values")

        if not any(vector):

            raise ValueError("Zero embedding")

    return embeddings


if __name__ == "__main__":

    vectors = generate_embeddings([
        "Revenue means completed order amount."
    ])

    print("Number of vectors:", len(vectors))

    print("Dimensions:", len(vectors[0]))

    print("First 5 values:", vectors[0][:5])