#!/bin/sh
set -eu

ensure_model() {
    if ollama show "$1" >/dev/null 2>&1; then
        printf 'Model available: %s\n' "$1"
    else
        ollama pull "$1"
    fi
}

ensure_model "${AGENT_MODEL:-qwen2.5:7b}"
ensure_model "${EMBED_MODEL:-nomic-embed-text:latest}"
if [ "${RAG_RERANK:-false}" = true ]; then
    ensure_model "${RERANK_MODEL:-qwen2.5:7b}"
fi
