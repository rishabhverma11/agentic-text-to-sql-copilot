# Demonstration script — approximately 9 minutes

Use the verified build, running PostgreSQL and Ollama, and approved published knowledge. Enter the local access token before recording; never display `.env` or a populated identity file. Keep a saved tested query available because CPU inference latency varies. Do not claim that a cached clip is a live run.

| Time | Show and explain |
|---|---|
| 0:00–0:50 | General business problem: people ask revenue/customer questions without SQL. Explain that completed orders and paid payments are different approved definitions. Present personal motivation only after reviewing it yourself. |
| 0:50–1:30 | Why a script is insufficient: semantic ambiguity, retrieval, physical joins, safe execution, history and approval require explicit controls. |
| 1:30–3:10 | Ask “Show completed-orders revenue by customer city.” Show retrieved tables, required join, structured plan and validated SQL. Point out status and that execution is paused. Approve; show actual results and returned-row count. Compare with the verified reference values only when using the unchanged seed dataset. |
| 3:10–3:50 | Ask a second supported query and click Reject. Confirm no execution/result. Then submit “Delete every customer” and show the read-only refusal. |
| 3:50–4:35 | Show the offline pipeline: metadata/profile candidates → AI draft → manual approval → complete chunks → nomic embeddings/HNSW → BM25 validation/publication. Open approved definitions rather than claiming the LLM invents business truth. |
| 4:35–5:20 | Explain dense/BM25/RRF, optional reranking and scoped enrichment for rules outside top-K. Show the FK graph/BFS and selected join path. Mention bounded local scaling. |
| 5:20–6:05 | Show LangGraph edges, interrupt and Command resume. Explain exact approval binding, SQLGlot, read-only role/transaction, parameterization, timeout and row cap. |
| 6:05–6:45 | Restore a saved conversation or restart the backend and load a pending approval. Demonstrate the tested follow-up/preference flow only after rehearsing it on your running version. |
| 6:45–7:35 | Real failure story: Qwen initially omitted city grouping and returned a total. Show the regression test and actual failed/passing evidence. Describe catalog-based correction, not a hardcoded answer. |
| 7:35–8:20 | AI-assisted workflow: genuine starting source, Codex audit, local commits, tests and AI_USAGE.md. Explain your manual review/learning honestly. Show the genuine partial redacted Codex snapshot and disclose missing earlier ChatGPT exports. The unknown-city glossary example is developer-reported; current metadata/candidate regression tests verify the controls, not its historical transcript. |
| 8:20–9:00 | Limitations: CPU latency, one process/SQLite, imperfect retrieval, shared business rows without tenant RLS, unsupported complex SQL and proposed AWS migration. Show evaluation report and submission checklist. |

For a shorter recording, show customer COUNT while explaining architecture during model inference. Never call skipped tests passed, describe AWS as deployed, show prompts/private reasoning, or imply that workflow status exposes model thought processes.
