# Evaluation report

Date: 2026-12-30. All results below are actual local runs, not estimated accuracy claims. The supplied historical `evals/results.json` is preserved in baseline commit 0134680; the current file is a fresh ten-case evaluation. The golden dataset was preserved.

## Environment and commands

Windows, Python 3.12.10, existing pg8000 PostgreSQL connections, LangGraph 1.3.6, SQLite checkpointer 3.2.0, SQLGlot 30.41.0, Ollama qwen2.5:7b and nomic-embed-text:latest. Native frontend build used Node 26.15.1/Vite 8.4.6; container frontend used Node 24. The project is intended for the developer's CPU laptop; no throughput/service-level benchmark is claimed.

| Check | Actual result |
|---|---|
| Baseline Pytest | Unavailable; no original tests directory. Pytest was installed in the project venv. |
| Final deterministic + live PostgreSQL suite, model tests excluded | 54 passed, 6 deselected, 18.05 seconds (final run). |
| Five real-model required questions | 5 passed, 43 deselected, 173.89 seconds for that run. |
| Real follow-up and cross-conversation saved preference | 1 passed, 49 deselected, 156.00 seconds. This one test runs three real queries and checks actual results/selected definition. |
| Default test run before final additions | 38 passed, 6 skipped (live PostgreSQL disabled), 6 deselected by explicit `not ollama` marker. Skipped/deselected are not passes. |
| Native frontend production build | Passed. |
| `npm run lint` | Exited 0. |
| `docker compose --env-file .env.example config --quiet` | Passed. |
| Backend/frontend Docker image builds | Passed. Backend image also upgrades the vulnerable build-tool pip. |
| Isolated complete Compose deployment | Passed: healthy fresh stack, repeated initialization, approved ingestion, readiness, nginx/API proxy, real COUNT=5 with approval, unsafe-write refusal and cleanup of only test resources. |
| Python dependency audit | Initially found 12 advisory entries affecting pip 25.0.1 (some duplicate IDs); after pip 26.3.1 update, no known vulnerabilities found. |
| npm audit | 0 known vulnerabilities at scan time. |
| `pip check` | No broken requirements. |
| Optional real reranker smoke | retrieved / ollama_listwise; this single check does not establish retrieval-quality improvement. |
| Candidate/history secret scan | 0 findings at the recorded scan; final scan is repeated before delivery. Pattern/exact-value scan is limited and still needs human review. |

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:LEDGER_RUN_INTEGRATION='1'
.\.venv\Scripts\python.exe -m pytest -q -m 'not ollama' --tb=short
$env:LEDGER_RUN_OLLAMA='1'
.\.venv\Scripts\python.exe -m pytest -q -m ollama --tb=short
$env:RAG_RERANK='false'
.\.venv\Scripts\python.exe -m evals.evaluate
.\.venv\Scripts\python.exe -m pip_audit --local
.\.venv\Scripts\python.exe scripts/secret_scan.py
docker compose --env-file .env.example build
.\.venv\Scripts\python.exe scripts/verify_deployment.py
```

Model tests use temporary owner-scoped SQLite state, real published knowledge, real hybrid retrieval, real intent/planning output, real interrupt/resume and SELECT-only database execution. Deterministic tests mock the LLM; PostgreSQL integration tests independently calculate expected values using trusted reference SQL. Tests do not write or destroy business rows. XML run artifacts are kept privately under ignored artifacts/.

## Required business questions

| Question | Actual result on current demo | Independent check |
|---|---|---|
| How many customers do we have? | 5 | SELECT COUNT(*) over retail.customers |
| What is the average product price? | 1000 | AVG of catalogue product price |
| What is the completed-orders revenue? | 8000 | SUM orders.amount with status=completed |
| Completed-orders revenue by customer city | Delhi 2500; Kanpur 3400; Mumbai 700; Pune 1400 | Independently written FK join and grouped SUM |
| Completed-orders revenue from premium customers | 6800 | Independently written customer-tier join/filter and completed-order SUM |

These values are observations of the supplied demo data, not runtime constants. SQL tests compare independent query results at run time and account for ordering. Decimal precision is retained as strings in API JSON. The follow-up test verifies the premium result again; a new conversation with saved paid-payment preference must select the payments metric rather than relying on coincidentally equal totals.

## Fresh RAG evaluation

Published version: b83650c6d975ce0436c56223d7e1433efd9d737025a26a35834cf496be2debff. 27 chunks: 5 schema, 10 semantic_layer, 12 business_glossary. Ten preserved golden questions, K=5, candidate K=10. Reranking was disabled; every method field is rrf_only. Thus rrf_rerank is the RRF baseline in this run, not evidence of reranker improvement.

| Strategy | Precision@5 | Recall@5 | MRR@5 | Required semantic-rule Recall@5 |
|---|---:|---:|---:|---:|
| Dense | 0.46 | 0.7000 | 0.95 | 1.0000 |
| Python BM25 | 0.40 | 0.6250 | 0.725 | 0.8889 |
| RRF | 0.50 | 0.7667 | 0.90 | 1.0000 |
| RRF/rerank-disabled | 0.50 | 0.7667 | 0.90 | 1.0000 |

Table precision=0.65, table recall=0.975, exact table match=0.30 and exact join match=0.30 at retrieval/schema-linking stage. This stage can overretrieve tables; validated planning subsequently prunes them. The required five final plans were tested for exact table/join requirements. Per-case enriched semantic-rule recall is recorded separately in evals/results.json. A case without required semantic documents has null recall for that submetric, not an invented success.

Timings in results.json are actual measured local observations, with concurrent local workloads and cache effects. They are not stable latency promises. The small curated dataset is not a broad accuracy benchmark. Q03's text asks about all orders while its expected semantic rule now represents completed orders in the approved glossary; the preserved dataset therefore needs developer review before claiming general semantic coverage.

## Failures found and corrected

- New timeout options initially assumed psycopg; the existing pg8000 driver rejected connect_timeout. Shared driver-aware engine creation fixed it.
- Five initial live integration cases failed because SQLAlchemy inferred an integer empty-list expansion for textual rule IDs. Explicit String binding fixed them.
- Sparse publication initially used an untyped IS NULL parameter under pg8000. Explicit text casts fixed it; repeated real ingestion then passed.
- Initial real model run: 4 passed, 1 failed. The city query omitted grouping and returned the total. Physical-catalog dimension verification fixed the omission and a regression test preserves it.
- An intermediate city-only retry returned execution_error while publication was changing; that run is not counted as a pass. A subsequent stable five-case model run passed.
- Windows test cleanup initially left an open SQLite handle. Explicit session cleanup plus closing the separately reopened test connection fixed it; a run that failed teardown was not counted as a passing suite.
- Initial isolated deployment verifier used an unsupported Compose run flag. It was corrected; the complete fresh-stack test subsequently passed and removed its own temporary volumes.
- Initial baseline frontend build was invoked from the wrong working directory. Running from frontend succeeded; no application bug is claimed for that command mistake.

## Coverage and remaining limitations

Deterministic tests cover canonical IDs, missing-rule recovery, count versus record plans, physical dimensions, fanout, SQL attacks/plan disagreement, parameter binding, bounded repair, prompt/write refusal, model failure, owner isolation, browser-SQL rejection, stale/repeated approval, request replay, history bounds/reset, saved preference scope/removal, follow-up inputs and reopened SQLite checkpoints. Additional retrieval tests cover RRF/metrics, publication content, changed scope and reranker failure fallback.

A live PostgreSQL test also proves the shared execution guard prevents the publisher's exclusive advisory lock from being acquired between final validation and execution. The Docker smoke checks real approval/execution with this guard enabled.

No full browser automation, accessibility audit, concurrency/load benchmark, crash-at-every-instruction fault injection, enterprise identity, distributed deployment or tenant business-row RLS was performed. Human browser rehearsal, video recording and genuine historical session exports remain manual. Automated checks do not prove all natural-language semantics: unfamiliar dimension synonyms, complex SQL, multi-metric analysis and fanout queries remain constrained or unsupported. No skipped/unexecuted check is counted as passing.
