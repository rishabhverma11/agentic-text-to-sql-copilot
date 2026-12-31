# AI usage disclosure

## AI used to develop LedgerAI

The developer reports building LedgerAI incrementally with ChatGPT while learning RAG, LangGraph, Python, SQL validation, security and system design. The original source was supplied without Git metadata, so previous author-by-line attribution, model versions, session dates and manual testing cannot be independently reconstructed. The developer must review these details before submission. No employment experience or historical commits have been invented.

During the 2026-12-30 Codex-assisted session, the assistant read the repository and approved configuration, probed actual services, recorded an audit, changed existing modules, added tests and documentation, and executed the verification described in docs/EVALUATION_REPORT.md. The developer authorized Git initialization and supplied the commit identity. The baseline and subsequent local commits are real work from this session; the baseline is not the project's original development history. No Git history was rewritten and nothing was pushed.

The exact ChatGPT models used before this session and independently attested Codex serving snapshot remain unavailable. A genuine local primary-session log labels its model gpt-6.1-sol; the export manifest records this observed label without claiming independent model attestation. Code present before the baseline cannot reliably be labeled human-written or AI-generated. New edits in this audit were Codex-assisted and require developer review; executing tests does not substitute for understanding them. No invented AI co-author identity has been added. New final-audit commits disclose AI assistance with an AI-Assisted-By trailer; older commits are preserved. A required challenge-specific Co-authored-by convention, if any, needs developer confirmation rather than an invented email or rewritten history.

Verified development examples:

- The original online retrieval used Python BM25 while offline publication/Compose still used OpenSearch. This session completed the migration; earlier connectivity problems are developer-reported context.
- Actual stored document types were queried: schema, semantic_layer and business_glossary. The planner accepted these types; the confirmed remaining mismatch was canonical rule IDs versus prefixed semantic document IDs, plus missing top-K rules.
- Unqualified column SQL is rejected by the AST validator. Deterministic generation now consistently uses aliases; the developer's earlier alias-error experience is not represented as a recovered historical transcript.
- The original helper ignored caller output budgets. Corrected budgets, bounded transient HTTP retries/timeouts and reranker fallback were implemented and tested.
- Existing SQLite checkpoint/history/preference code was extended with owner isolation, registry, approval and receipts. Reopening SQLite and resuming a real LangGraph interrupt was tested.
- Real Qwen inference omitted city grouping. A test failed against independently written SQL; a catalog-based correction and regression test were added, then the five-case model run passed.
- Real integration tests caught pg8000 timeout and PostgreSQL parameter-type issues in new code; these were corrected before successful reruns.

The final submission audit reran the exact five questions and trusted SQL, follow-up/preferences, database/security regressions, real-model prompt injection, optional reranking, dependencies, retrieval evaluation and a complete isolated Docker/browser workflow. It removed an unsafe optional debug printer, made 413 responses observable and corrected result metadata separators. The browser test uses installed Edge and Node built-ins; the export helper uses existing Python dependencies. No application redesign or additional runtime infrastructure was introduced.

A later filesystem check recovered the genuine primary Codex session from local storage. scripts/export_visible_history.py selected 31 visible messages into docs/ai-history/redacted, preserving timestamps and recording a source-snapshot hash, actual model label, redactions and omissions. The assistant inspected this selected copy; private reasoning, hidden instructions, tools, account metadata and internal approval-review sessions were excluded. Earlier comments that exports were unavailable are retained as historical statements, followed by the correction. Three export privacy-boundary tests passed.

The developer has yet to confirm a complete manual source review, public-release privacy review and video rehearsal/recording. Earlier ChatGPT exports were not recovered. The Codex snapshot ends before completion of this ongoing turn and is explicitly partial. See docs/ai-history/README.md for completion/export actions. Audit and evaluation documents are new reports, not original conversations.

## AI used by LedgerAI at runtime

- Ollama qwen2.5:7b: structured intent classification, follow-up/preference resolution, semantic plan selection and optional reranking. The legacy optional LLM SQL mode exists, but deterministic compilation is the default.
- Ollama nomic-embed-text:latest: 768-dimensional dense embeddings with query/document prefixes. Knowledge stores the installed model digest, not just a mutable tag.
- Python BM25 and RRF are deterministic retrieval methods; SQL compilation, SQLGlot validation, human approval checks, database execution and simple answer formatting are deterministic Python/SQL.

No OpenAI runtime API, paid model API, external MCP runtime agent or autonomous multi-agent system was added. The host-provided OpenAI Docs skill was actually used for configuration guidance; it is a managed generic skill, not an invented repository-specific extension. Host command/file and documentation tools are development assistance, not LedgerAI runtime integrations. All reported metrics are from actual runs; skipped checks are identified separately.

## Local-reviewer preparation on 2026-12-31

The user requested a simpler clone-and-run path without mandatory cloud hosting. Codex retained the existing application and added an optional Compose override that runs the existing Ollama service locally, downloads/caches models, and completes approved ingestion before backend startup. A standard-library setup helper creates independent private credentials without overwriting .env. README was shortened around that path; no host Python/Node/Ollama is needed for normal Docker use. Existing native/host workflows remain available.

A fresh real-model run found three classification failures: monetary revenue-value questions were routed to glossary answers. The classifier instructions were clarified, and an actual definition-routing regression was added. The corrected eight-test model run passed; the failed run is preserved. Core/database tests and bootstrap privacy/preservation tests also passed: 71 distinct cases across three passing groups. An independent clean clone then passed cold Docker startup with its own model downloads, all five trusted-SQL comparisons, follow-up/preferences, restart/checkpoint/rejection, repeat initialization, cached startup and real Edge browser controls. Only its temporary containers/volumes were removed. LOCAL_SUBMISSION_REPORT.md records exact commands, counts, CPU timings and limits. This is AI-assisted work subject to developer review, not evidence of human authorship or completed public-release approval.
