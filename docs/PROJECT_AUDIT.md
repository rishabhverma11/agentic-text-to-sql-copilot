# LedgerAI repository audit

Audit date: 2026-12-30. Findings below describe the supplied baseline before implementation.

## Confirmed architecture and working pieces

Python modules extract PostgreSQL retail metadata, profile bounded samples, propose structured business knowledge with Qwen, require `status: approved`, create structure-aware chunks, embed with nomic-embed-text (768 dimensions), and store versioned chunks in pgvector with HNSW. Online retrieval uses Python BM25, dense search, RRF, optional Ollama reranking and a foreign-key BFS. A LangGraph StateGraph plans and validates SQL, using SQLite checkpoints and a saved revenue preference. React/Vite calls authenticated FastAPI endpoints.

The live source connection authenticates as `ledger_reader`; knowledge read/write connections authenticate as `ledger_search`/`ledger_ingest`. Read-only probes succeeded. The live store contains 5 schema, 10 semantic_layer and 12 business_glossary chunks, with one published version. Ollama reports qwen2.5:7b and nomic-embed-text:latest installed. No database content was changed during the audit.

## Confirmed bugs and incomplete features

- No Git repository, root README, AGENTS.md, project Codex configuration, Dockerfiles or tests directory existed. No original commit history is available in this workspace. User subsequently authorized a genuine baseline.
- requirements.txt omits FastAPI, Uvicorn, LangGraph, SQLite checkpointer, SQLGlot, python-dotenv, BM25 and Pytest.
- Online BM25 migration is real, but sparse ingestion and Compose still require OpenSearch.
- Stored document types match ingestion. Planner accepts both current/legacy types, but indexes rules by `semantic:<id>` document IDs, while embedded rules have unprefixed IDs. This can make valid LLM choices fail.
- Only COUNT gets targeted missing-rule lookup. AVG/SUM/filter rules may be absent from top-K.
- LLM helper always sends num_predict=128, ignoring larger caller budgets and truncating plans.
- SQL generation unnecessarily asks the LLM to restate a complete deterministic plan before a deterministic repair.
- Schema linking includes every edge among selected tables; cycles, ambiguous relationships and aggregate fanout are not guarded.
- SQL validation is a substantial independent AST guardrail, but row limits are hardcoded and table aliases are not explicitly required.
- Graph stops after SQL validation. Approval, execution, result formatting and knowledge-answer nodes are absent.
- Authentication supports a single configured owner, with a server-derived checkpoint namespace. There is no conversation registry, approval endpoint, durable execution receipt or conversation listing.
- Existing memory bounds history and resets SQL each turn; no tests verify those guarantees.
- Embeddings and draft generation hardcode host Ollama URLs, preventing container connectivity.
- API health always says ready; no dependency readiness, request correlation, rate limiting or structured stage timing exists.
- Frontend shows validated SQL only; approval and results are absent. Existing visual design can be extended.
- Database initialization is not repeatable; role credentials and Compose admin credentials are embedded demonstration defaults.

## Security assessment

Positive controls include constant-time token comparison, server-controlled scope, parameterized knowledge lookups, manually approved knowledge, published-version retrieval, a database reader role and fail-closed SQL AST validation. Missing controls include binding approval to exact saved state, rechecking publication/physical authorization before execution, query result limits/timeouts at execution, durable duplicate prevention and multi-owner thread authorization. The demo is a shared retail dataset, not tenant-isolated business rows. Environment files and SQLite checkpoints must never be published. Actual deployment privileges still need verification beyond the read-only role name.

## Baseline verification

- PostgreSQL and Ollama connectivity: succeeded with read-only probes.
- Pytest: unavailable (`No module named pytest`); no baseline test suite found.
- Existing evals/golden_dataset.json has 10 cases. evals/results.json is a supplied historical report, not a fresh run. It records rrf_only for every case; no reranker improvement can be inferred.
- Docker daemon: sandbox cannot access its named pipe; configuration and image builds require separate verification.
- Node exists at C:/Program Files/nodejs/node.exe but is absent from PATH. Frontend dependencies exist. Build must run with frontend as working directory.

## Implementation plan

1. Preserve a secret-free source baseline; document and enforce project conventions.
2. Fix scoped canonical rule resolution, bounded lookups, join trees/fanout checks, model budgets and deterministic SQL compilation.
3. Extend the existing graph with interrupt/resume approval, independent pre-execution checks, reader execution and deterministic answers.
4. Add owner-scoped durable conversation/approval records, safe API errors, readiness, basic local concurrency/rate controls and correlated measurements.
5. Extend existing React UI for pending approvals, restored conversations and real result tables.
6. Remove OpenSearch from ingestion/deployment, supply repeatable initialization and container setup.
7. Add deterministic/security tests and separately run actual database/model evaluations; record failures and unexecuted checks honestly.
8. Prepare architecture, security, deployment, AI disclosure, genuine-history instructions and demo/submission documents.

## Assumptions and limits

Human authorship, earlier ChatGPT model versions and genuine session exports cannot be established from source files. Do not invent them. Motivation will be described as a general business problem, not claimed personal experience. No AWS resources will be created. Local SQLite and in-process controls target one backend instance.
