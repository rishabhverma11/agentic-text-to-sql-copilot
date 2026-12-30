import math
import httpx


OLLAMA_URL = "http://127.0.0.1:11434"

EMBED_MODEL = "nomic-embed-text:latest"

DIMENSION = 768


def get_model_key():

    response = httpx.get(
        f"{OLLAMA_URL}/api/tags",
        timeout=30
    )

    response.raise_for_status()

    for model in response.json()["models"]:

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

    response = httpx.post(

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

    response.raise_for_status()

    embeddings = response.json()["embeddings"]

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