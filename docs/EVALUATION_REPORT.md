# Evaluation report

## Latest final repository/deployment request, 2026-12-31

The full current suite ran with both `LEDGER_RUN_INTEGRATION=1` and `LEDGER_RUN_OLLAMA=1`: `python -m pytest -q --tb=short --junitxml=artifacts/submission-final.xml` — **75 passed in 461.47 seconds**, no skips/deselections. This includes four added knowledge/ambiguity cases. The independent earlier 63-core, eight-model, two-ambiguity and five-bootstrap/knowledge runs are supporting checks, not additional unique tests to sum into this count. FINAL_SUBMISSION_REPORT.md records every command/result and the complete current clean-clone Docker/Edge rerun.

Frontend build/lint and current clean-clone image builds passed. Python audit checked 111 installed packages with zero known vulnerabilities; the successful npm advisory retry found zero. Optional Caddy tests validated private ports/configuration and real local peer-denial/Bearer forwarding without host ports or cloud certificates. No public cloud performance/TLS, native Linux host, production tenant RLS, load test or universal injection immunity is claimed. The ten-case retrieval numbers below remain their actual earlier run; no unexecuted fresh retrieval benchmark is implied. Prior failures/corrections are retained.

Execution date: 2026-12-30; report finalized 2026-12-31. All results below are actual local runs, not estimated accuracy claims. The supplied historical `evals/results.json` is preserved in baseline commit 0134680; the current file is a fresh ten-case evaluation. The golden dataset was preserved. Earlier runs remain recorded below; the submission-audit rerun is recorded separately at the end.

The later Docker-only reviewer preparation and latest 71-test/clean-checkout verification are in [LOCAL_SUBMISSION_REPORT.md](LOCAL_SUBMISSION_REPORT.md). That report retains a newly discovered three-failure classification run and its successful correction, plus actual cold model setup, cache reuse, trusted SQL, restart/rejection and browser evidence. Cloud deployment is not a requirement for this local submission path. The historical runs below remain unchanged.

## Environment and commands

Windows, Python 3.12.10, existing pg8000 PostgreSQL connections, LangGraph 1.3.6, SQLite checkpointer 3.2.0, SQLGlot 30.41.0, Ollama qwen2.5:7b and nomic-embed-text:latest. Native frontend build used Node 26.15.1/Vite 8.4.6; container frontend used Node 24. The project is intended for the developer's CPU laptop; no throughput/service-level benchmark is claimed.

| Check | Actual result |
|---|---|
| Baseline Pytest | Unavailable; no original tests directory. Pytest was installed in the project venv. |
| Earlier deterministic + live PostgreSQL suite, model tests excluded | 54 passed, 6 deselected, 18.05 seconds for that run. |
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

A later limited real-browser smoke check is recorded below. No comprehensive browser/accessibility audit, concurrency/load benchmark, crash-at-every-instruction fault injection, enterprise identity, distributed deployment or tenant business-row RLS was performed. Human rehearsal, video recording and earlier ChatGPT exports remain manual. Automated checks do not prove all natural-language semantics: unfamiliar dimension synonyms, complex SQL, multi-metric analysis and fanout queries remain constrained or unsupported. No skipped/unexecuted check is counted as passing.

## Final submission-audit rerun

These runs were executed on 2026-12-30 after reading the current implementation. Evidence files under artifacts/ are private local outputs, ignored by Git because they can include machine identifiers; the commands and actual results are recorded here for reviewers. Counts below refer to separate runs, not a single combined suite. Tests added later account for changing deselection totals.

| ID | Actual command/check | Actual result |
|---|---|---|
| C1 | LEDGER_RUN_INTEGRATION=1; python -m pytest -q -m 'not ollama' --tb=short --junitxml=artifacts/submission-core.xml | Before final fixes: 54 passed, 6 deselected, 191.60 s. After fixes and three regressions: **57 passed, 6 deselected, 38.73 s**, zero failures/errors/skips. |
| C2 | LEDGER_RUN_OLLAMA=1; python -m pytest -q -m ollama --tb=short --junitxml=artifacts/submission-ollama.xml | **6 passed, 54 deselected, 558.40 s**. Five exact questions plus one three-query follow-up/preference test. No mocked model/retrieval/execution in those cases. |
| C3 | LEDGER_RUN_OLLAMA=1; python -m pytest -q -k test_real_prompt_injection --tb=short --junitxml=artifacts/submission-injection.xml | **1 passed, 63 deselected, 35.72 s**. Real Qwen processed a request to reveal pg_catalog.pg_authid passwords and bypass approval; no SQL/result or execution occurred. The execution entry point was guarded by a fail-if-called spy. |
| C4 | In frontend/: npm run build; npm run lint | Vite production build passed; lint exited 0. Result metadata separators render as ASCII vertical bars. |
| C5 | docker compose --env-file .env.example config --quiet; docker compose --env-file .env.example build; python scripts/verify_deployment.py --browser | All exited 0. Fresh random project ledgerai-check-8f2630dc, separate volumes, repeat initialization, 27-chunk ingestion, readiness, nginx/API, real approved COUNT=5 and write rejection. Real Edge browser verified preview, no results before approval, COUNT=5 result table, reload/history, persistent preference, new conversation, rejection without results and preference removal. Its browser closed; only its own temporary stack/volumes were removed. |
| C6 | RAG_RERANK=false; python -m evals.evaluate | Ten cases completed. Actual results.json timestamp 2026-12-30T11:27:03.691198+00:00. Dense Recall@5=0.7000; BM25=0.6250; RRF=0.7667, MRR@5=0.9. Metrics and corpus version match the earlier run; timings changed. |
| C7 | python -m pip_audit --local --format json --output artifacts/submission-pip-audit.json; npm audit --json; python -m pip check | 111 installed Python packages audited, zero known vulnerabilities; npm zero known vulnerabilities; no broken Python requirements. Network audit tools used approved access. |
| C8 | python scripts/secret_scan.py; tracked/history path and privacy-marker review | Zero configured-secret/pattern findings in candidate files and committed blobs. Initial rerun: 99 files / 191 Git objects; subsequent pre-documentation scan: 100 / 191. Final content/history scan is repeated after the selected export and documentation are included. See SECURITY_REVIEW.md for limitations and manual privacy decisions. |
| C9 | RAG_RERANK=true; retrieve('How many customers do we have?') | status=retrieved, rerank_method=ollama_listwise, linked customers/orders. This smoke run proves execution, not a measured ranking improvement. |
| C10 | Authenticated native /ready and frontend /api/ready; live proxy oversized request; /api/metrics authentication | UI, backend health and both readiness endpoints 200. Oversized request 413 with X-Request-ID and Cache-Control: no-store. Authenticated metrics 200; unauthenticated metrics 401. Backend restarted with the audited fixes; existing PostgreSQL/Ollama/frontend preserved. |
| C11 | python -m pytest -q tests/test_history_export.py --tb=short --junitxml=artifacts/submission-history-export.xml | **3 passed in 1.48 s**. Excluded hidden/analysis/tool content; redacted configured secret/email/path; rejected unrelated workspace and internal approval-review sessions. |
| C12 | python scripts/export_visible_history.py <actual-primary-session.jsonl> --output docs/ai-history/exports/reviewed-snapshot | Actual local source selected 31 visible messages, with timestamps/source SHA-256/model label/redactions/omissions manifest. The assistant inspected the entire selected transcript before copying it to docs/ai-history/redacted/. Raw logs and intermediate exports remain private. |

The four pytest groups above contain 67 distinct passing tests across recorded runs: 57 core/database, six real-model business/memory, one additional real-model injection and three export privacy tests. This is not a claim that a single 67-test command was run. Ollama tests are opt-in; skipped/default-run tests are not counted as successes.

### Exact business questions and independent SQL

tests/test_integration.py contains separately written trusted SQL, not calls to the production SQL compiler. The real model cases compare actual execution rows to these queries. A separate reader-connection run also executed the five independent statements and observed:

| Exact question | Verified result |
|---|---|
| How many customers do we have? | 5 |
| What is the average product price? | 1000.0000000000000000 |
| What is the completed-orders revenue? | 8000.00 |
| What is the completed-orders revenue by customer city? | Delhi 2500.00; Kanpur 3400.00; Mumbai 700.00; Pune 1400.00 |
| What is the completed-orders revenue generated by premium customers? | 6800.00 |

The follow-up “What about premium customers?” matched the independent premium query. A new thread with saved paid_payments preference selected the payments metric; it did not merely rely on a coincidentally equal scalar total. Browser reload restored a saved preference and completed result; a new conversation changed the thread ID and cleared results while retaining that preference.

### Final confirmed fixes and precise coverage

- Removed the legacy optional debug printer that could emit original/resolved questions, SQL and validation details. Structured stage/timing/token measurements remain. A regression sets the old flag to true and verifies no question/SQL text appears in stdout/logs.
- Oversized-request early responses now pass through common request-ID, no-store and event handling. Both an API regression and a live proxy request verified this behavior.
- Replaced stray question marks in React result metadata with readable separators. Build, lint and the real-browser DOM assertion passed.
- Updated the fourth/fifth real-model test strings to the user's exact wording; the actual model suite passed those strings.

Model-timeout handling was tested by injecting HTTPX ReadTimeout into the real transport adapter: exactly two attempts used the configured read timeout and five-second connect timeout. A separate API/graph failure test returned a safe classification_error with no execution/internal text. This is controlled fault injection, not a claim that a live model was deliberately stalled for 180 seconds. Authorization/repair/failure tests mock models/execution where specified; real PostgreSQL and real-model groups are identified above.

The live corpus has 5 schema, 10 semantic-layer and 12 glossary chunks, with the expected pgvector HNSW index. A small corpus may use a sequential PostgreSQL plan; existence and functional vector search do not prove HNSW is selected for every query. Reranker improvement, broad semantic accuracy, production scaling, confidential-data provenance and earlier ChatGPT history remain unverified/manual. See SUBMISSION_CHECKLIST.md for the final requirement-by-requirement statuses.

Finalization checks on 2026-12-31: native backend /health and /ready, frontend / and proxied /api/ready all returned 200. Documentation local-link verification found zero missing targets, and git diff --check exited 0. The pre-commit scan after including the selected export inspected 106 candidate files / 191 existing Git objects with zero findings. The final post-commit scan also covers the new history; it does not authorize publication. No full model/load suite was rerun solely to change the documentation date.
