#!/bin/sh
set -eu

ollama pull "${AGENT_MODEL:-qwen2.5:7b}"
ollama pull "${EMBED_MODEL:-nomic-embed-text:latest}"
if [ "${RAG_RERANK:-false}" = true ]; then
    ollama pull "${RERANK_MODEL:-qwen2.5:7b}"
fi
