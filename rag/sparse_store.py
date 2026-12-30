"""Python BM25 validation used when publishing a dense knowledge version."""
from rank_bm25 import BM25Okapi
from rag.retrieval_store import tokenize


def validate_corpus(contents):
    corpus = [tokenize(content) for content in contents]
    if not corpus or any(not tokens for tokens in corpus):
        raise ValueError("Cannot publish empty sparse documents.")
    BM25Okapi(corpus)
    return len(corpus)
