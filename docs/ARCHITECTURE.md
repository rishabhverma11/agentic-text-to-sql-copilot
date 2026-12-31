# Architecture

The README contains system, offline-ingestion, hybrid-retrieval and workflow diagrams. Local runtime remains the existing single-process architecture described below. Optional allowlisted HTTPS ingress is in PUBLIC_DEMO_DEPLOYMENT.md; AWS_PRODUCTION_ARCHITECTURE.md is a separate unimplemented production proposal.

## Existing stack and responsibilities

FastAPI exposes an authenticated API; React/Vite is the browser interface. SQLAlchemy supports the existing pg8000 URLs and new psycopg URLs. Ollama serves qwen2.5:7b structured output and nomic-embed-text:latest 768-dimensional embeddings. SQLGlot independently checks PostgreSQL SQL. LangGraph 1.3.6 orchestrates state and persistent SQLite checkpoints.

`rag/metadata.py`, `profiling.py` and `candidates.py` discover physical metadata and bounded profile samples. Sensitive fields are excluded from profiling heuristically; this is not a complete PII classifier. `knowledge_generator.py` proposes candidate-based definitions, `knowledge_loader.py` requires manual approval, and `knowledge_validation.py` checks IDs, tables, columns and metric types. `documents.py` and `chunking.py` preserve complete structures rather than arbitrary text windows.

`ingest_dense.py` hashes a manifest into an immutable version, reuses scoped content-hash embeddings, locks publication scope and writes a transactionally complete dense version. `ingest_sparse.py` validates the bounded BM25 corpus and atomically publishes it. Repeated ingestion reuses the same version and never overwrites business rows. A previous published version remains available; new approval requests must use the current publication.

`retrieval_store.py` scopes every lookup by tenant, group and version. Dense/BM25 searches run concurrently with copied request context, then RRF fuses ranks. `ranking.py` optionally asks Qwen to reorder bounded candidates, falling back to RRF on timeout or malformed output. `schema_linking.py` builds a bounded authorized FK graph locally; only selected schemas and required bridge tables enter the LLM context. It chooses a join tree and rejects multiple FK edges between a required pair.

`planner.py` enriches the bounded retrieved tables and referenced glossary IDs with missing approved semantic rules. It indexes canonical rule IDs, loads physical columns, asks Qwen for a Pydantic `PlanChoice`, resolves literal dimension names omitted by the model, prunes unused tables and checks physical FK/uniqueness constraints. Aggregate joins must go from the metric grain to unique parent keys; fanout is refused.

`sql_generator.py` deterministically compiles the supported plan. An optional legacy LLM mode remains available via `LEDGER_SQL_GENERATION=llm`; generation/repair is limited to two total attempts. `sql_validation.py` allows only a narrow AST, exact approved semantics and a server row cap. COUNT(*) is supported while unrestricted SELECT * is refused.

## State graph

```mermaid
flowchart TD
    START --> prepare_turn --> validate_question
    validate_question --> resolve_question --> classify_intent
    classify_intent --> retrieve_context --> assess_context
    classify_intent --> respond_without_rag --> finish_turn
    assess_context -->|knowledge| answer_knowledge --> finish_turn
    assess_context -->|data| plan_query --> generate_sql --> validate_sql
    validate_sql -->|repair, at most once| generate_sql
    validate_sql -->|valid| prepare_approval --> human_approval
    human_approval -->|approve| execute_sql --> generate_answer --> finish_turn
    human_approval -->|reject| finish_turn
    validate_question -->|invalid or write| finish_turn
    plan_query -->|clarification or error| finish_turn
    validate_sql -->|invalid after two attempts| finish_turn
    execute_sql -->|error| finish_turn
    finish_turn --> END
```

State explicitly includes owner, thread/request/turn IDs, original/resolved question, intent, history, preference, retrieval scope/context, plan, SQL attempts, validation status, approval binding and results. `prepare_turn` clears all current-query artifacts. `finish_turn` replaces the current turn idempotently and keeps eight turns; only the last four are supplied for follow-up resolution.

## Approval and persistence

`prepare_approval` persists a safe preview/history before `human_approval` calls LangGraph `interrupt()`. The API resumes the same owner-scoped checkpoint with `Command(resume=...)`; it accepts a decision and IDs, never browser SQL. Interrupt behavior follows the [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/interrupts).

A SHA-256 binding identifies the exact owner, public thread, turn, original question, plan and validated SQL (including its scope). Execution rechecks current published knowledge, live metadata/FKs, plan agreement and SQL. A shared publication lock prevents ingestion from switching versions between that check and query completion. A durable SQLite execution claim is written before running a read. A completed receipt can be reused; an uncertain in-progress claim is never automatically replayed. This avoids duplicate execution after crashes but deliberately requires a fresh question after an uncertain outcome. It is not a distributed exactly-once guarantee.

`execution.py` verifies a nonprivileged reader role, starts a read-only transaction, sets timeouts and runs a bound recompilation of the saved plan. It fetches at most max_rows+1, reports truncation, preserves Decimal as strings and formats simple scalar answers without LLM invention.

Production multi-instance deployment needs PostgreSQL checkpoint/preference/receipt storage and distributed request coordination. SQLite files must not be shared over a network filesystem between workers.
