# AI usage disclosure

## AI used to develop LedgerAI

The developer reports building LedgerAI incrementally with ChatGPT while learning RAG, LangGraph, Python, SQL validation, security and system design. The original source was supplied without Git metadata, so previous author-by-line attribution, model versions, session dates and manual testing cannot be independently reconstructed. The developer must review these details before submission. No employment experience or historical commits have been invented.

During the 2026-12-30 Codex-assisted session, the assistant read the repository and approved configuration, probed actual services, recorded an audit, changed existing modules, added tests and documentation, and executed the verification described in docs/EVALUATION_REPORT.md. The developer authorized Git initialization and supplied the commit identity. The baseline and subsequent local commits are real work from this session; the baseline is not the project's original development history. No Git history was rewritten and nothing was pushed.

The exact ChatGPT models used before this session and exact Codex serving snapshot are unavailable from the repository and need developer review. Code present before the baseline cannot reliably be labeled human-written or AI-generated. New edits in this audit were Codex-assisted and require developer review; executing tests does not substitute for understanding them. No invented AI co-author identity has been added to commits.

Verified development examples:

- The original online retrieval used Python BM25 while offline publication/Compose still used OpenSearch. This session completed the migration; earlier connectivity problems are developer-reported context.
- Actual stored document types were queried: schema, semantic_layer and business_glossary. The planner accepted these types; the confirmed remaining mismatch was canonical rule IDs versus prefixed semantic document IDs, plus missing top-K rules.
- Unqualified column SQL is rejected by the AST validator. Deterministic generation now consistently uses aliases; the developer's earlier alias-error experience is not represented as a recovered historical transcript.
- The original helper ignored caller output budgets. Corrected budgets, bounded transient HTTP retries/timeouts and reranker fallback were implemented and tested.
- Existing SQLite checkpoint/history/preference code was extended with owner isolation, registry, approval and receipts. Reopening SQLite and resuming a real LangGraph interrupt was tested.
- Real Qwen inference omitted city grouping. A test failed against independently written SQL; a catalog-based correction and regression test were added, then the five-case model run passed.
- Real integration tests caught pg8000 timeout and PostgreSQL parameter-type issues in new code; these were corrected before successful reruns.

The developer has yet to confirm a complete manual source review and final browser/video rehearsal. Genuine old ChatGPT/Codex session exports were not accessible through this task. See docs/ai-history/README.md for the required export process. Audit and evaluation documents are new reports, not original conversations.

## AI used by LedgerAI at runtime

- Ollama qwen2.5:7b: structured intent classification, follow-up/preference resolution, semantic plan selection and optional reranking. The legacy optional LLM SQL mode exists, but deterministic compilation is the default.
- Ollama nomic-embed-text:latest: 768-dimensional dense embeddings with query/document prefixes. Knowledge stores the installed model digest, not just a mutable tag.
- Python BM25 and RRF are deterministic retrieval methods; SQL compilation, SQLGlot validation, human approval checks, database execution and simple answer formatting are deterministic Python/SQL.

No OpenAI runtime API, paid model API, external MCP runtime agent or autonomous multi-agent system was added. Host Codex documentation tools are development assistance, not LedgerAI runtime integrations. All reported metrics are from actual runs; skipped checks are identified separately.
