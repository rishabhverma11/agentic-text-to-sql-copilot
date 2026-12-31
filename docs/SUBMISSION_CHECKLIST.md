# Damco submission checklist

Latest final repository/deployment request: see [FINAL_SUBMISSION_REPORT.md](FINAL_SUBMISSION_REPORT.md) for the combined **75 passed** run, current clean-clone image/Edge verification, restricted optional HTTPS configuration, AWS proposal and exact local/GitHub commands. [LOCAL_SUBMISSION_REPORT.md](LOCAL_SUBMISSION_REPORT.md) preserves the prior genuine Docker-only cold-start/model-download evidence. Earlier tables below retain their original audit results; do not add their overlapping test counts together.

Audit execution: 2026-12-30. Report finalized: 2026-12-31. Overall submission status: **BLOCKED**. The bounded local application checks passed, but earlier AI history, developer review/attribution, public-release privacy approval and demonstration recording remain incomplete. This report does not declare the project ready.

PASSED means the stated scope has actual evidence. FAILED means a confirmed unresolved failure. BLOCKED means a required action depends on the developer/external evidence. NOT VERIFIED means sufficient evidence was not obtained. Skipped/deselected tests are never passes. Command IDs C1-C12 below refer to the exact commands and real results in [EVALUATION_REPORT.md](EVALUATION_REPORT.md#final-submission-audit-rerun).

## Latest request: final repository and deployment preparation

| Requirement | Status | Evidence / relevant files | Test commands and actual result | Remaining manual action |
|---|---|---|---|---|
| 1. Audit repository, preserve stack and canonical public name | PASSED | Existing code preserved; API/React use Agentic Text-to-SQL Copilot. Fixed omitted Compose env controls and stale/hardcoded verifier images. | Both live flags enabled; `pytest -q --tb=short` — 75 passed, 461.47 s. Frontend build/lint and clean-clone images exit 0. | Review/understand final source. |
| 2. Public GitHub hygiene/environment/history scan | PASSED | .gitignore/.dockerignore, .env.example, setup helper, expanded provider patterns in secret_scan.py; source/all-ref scans documented in final report. | Ignore probes passed; no tracked env/users/data/artifacts/private/node_modules; dependency checks zero known vulnerabilities. | Human ownership/PII/identity/transcript review; approve destination/visibility. |
| 3. README with actual architecture and Windows/Linux setup | PASSED | README has system/offline/online/graph diagrams, features/stack, SQL/memory/approval/security/observability, structure, exact Docker setup, examples, results/limits and next steps. DEPLOYMENT.md has native commands. | Current clean clone generated private env/config and built images; prior separate Docker-only cold start passed. | Native Linux host procedure is documented but NOT VERIFIED on a separate machine. |
| 4. Damco AI evidence/configuration/history | BLOCKED | Real AGENTS, AI_USAGE, MCP disclosures, selected original prompts and genuine partial redacted Codex snapshot; no fictional custom config/MCP/extensions. Current glossary boundary regressions passed. | test_history_export.py and test_knowledge.py pass within full suite; latest prompt copy byte/hash comparison true. | Supply actual earlier ChatGPT/config evidence if available or disclose absence; review personal authorship/exports and co-author convention. |
| 5. Complete reproducible Docker application | PASSED | compose.yaml + compose.local.yaml: PG/pgvector, model cache/setup, approved ingestion, backend, frontend, health/dependencies/persistent volumes/private ports. | Prior cold model/database startup; current clean-clone fixed verifier `--browser` exit 0 with fresh PG/checkpoint volumes, repeat initializers, real ingestion/approval/COUNT and UI controls. | Use new credentials/volumes for a new installation; preserve old data. |
| 6. Public option and separate AWS production architecture | PASSED | PUBLIC_DEMO_DEPLOYMENT.md, compose.public.yaml, deploy/Caddyfile, AWS_PRODUCTION_ARCHITECTURE.md; current official price/sizing assumptions disclosed. | `python scripts/verify_public_config.py` passed config/private ports/peer 403/forged-header refusal/proxy 200/Bearer 401; no public ports opened by verifier. | Any real cloud/DNS/ACME/performance testing is NOT VERIFIED; obtain budget/deployment approval first. |
| 7. SQL/approval/auth/injection/timeout security | PASSED | Tests and SECURITY.md cover actual independent boundaries; controlled timeout injection identified; exact results compared with trusted reader SQL. | Full 75 cases pass, including actual model injection and another authenticated thread owner's 404. | Keep synthetic-only demo and private backups. Production business-row tenant isolation is FAILED/absent; do not claim RLS. |
| 8. Exact final scenarios and real results | PASSED | FINAL_SUBMISSION_REPORT.md numerical/clarification table; tests/test_integration.py, test_workflow.py and test_planning.py. | Customer 5; city totals match; explicit premium completed revenue 6800; ambiguous premium/general revenue clarifies; memory, repair, rejection and approval pass. | Rehearse supported wording and demonstrate ambiguity honestly. |
| 9. Branch/remote/history/meaningful commits/push commands | PASSED | Started master/a48de02/no remote. Genuine incremental commits retained. GITHUB_PUBLICATION.md has exact reviewed normal push commands. | Git status/log/remote inspected; no force/rebase/squash or push. | Approve/create actual destination; run push yourself only after review; public visibility is separate. |
| 10. Final report, manual actions and submission | BLOCKED | FINAL_SUBMISSION_REPORT.md, this checklist and DEMO_SCRIPT.md document work, tests, changes, run/push/deploy commands, estimates and limitations. | Actual automated checks above passed within scope. | Developer evidence/ownership/privacy approval and video recording remain. No unconditional readiness claim. |

Detailed earlier audit inventory follows. Production row-level data isolation, cloud execution and earlier AI history are not inferred from passing local tests.

## 1. Functional verification

| Requirement | Status | Evidence / relevant files | Commands and actual result | Remaining manual action |
|---|---|---|---|---|
| Offline knowledge ingestion | PASSED | rag/metadata.py, profiling.py, knowledge_generator.py, ingest_dense.py, ingest_sparse.py; fresh isolated stack ingested 27 chunks and published the expected version. | C5, C6: successful ingestion/evaluation; repeated initialization preserved rows. | Manually review/approve any future knowledge draft before ingestion. |
| Human-approved glossary and semantic layer | PASSED | config/knowledge_draft.md is supplied as approved; knowledge_loader.py and knowledge_validation.py reject unapproved/invalid input. Live corpus: 12 glossary and 10 semantic chunks. | C1, C5: validation/approval regressions and actual ingestion passed. | The original approver's identity is not independently attested; developer must stand behind the supplied definitions. |
| Dense pgvector/HNSW | PASSED | knowledge_schema.sql, rag/embeddings.py, retrieval_store.py; actual HNSW vector_cosine_ops index exists, 768-dimensional model/digest checked. | C5, C6: real vector retrieval succeeds; dense Recall@5 0.7000. | Benchmark/tune larger corpora; a small dataset may use a sequential plan. |
| Sparse Python BM25 | PASSED | rag/sparse_store.py, retrieval_store.py, ingest_sparse.py; online/offline use Python BM25, no OpenSearch deployment dependency. | C1, C5, C6: corpus validation and sparse Recall@5 0.6250. | None for the demonstrated bounded corpus. |
| RRF and optional reranking | PASSED | rag/ranking.py, retrieve.py; bounded candidate fusion and safe fallback. | C1, C6, C9: RRF Recall@5 0.7667/MRR 0.9; actual ollama_listwise smoke and fallback regressions. | No reranker quality improvement was established; it is disabled by default. |
| Schema linking and BFS | PASSED | rag/schema_linking.py, agent/planner.py; real FK paths, bridge tables, join tree, pruning, ambiguity/fanout refusal. | C1, C2, C6: plan/join regressions and real city/premium cases passed. | Review unsupported paths/dimension synonyms in unfamiliar questions. |
| LangGraph orchestration | PASSED | agent/graph.py, nodes.py, state.py; actual StateGraph, conditional edges and interrupt/resume. | C1, C2, C5: real graph and model/browser workflows passed. | None for one worker. |
| Intent classification | PASSED | agent/llm.py, nodes.py; structured Qwen classification plus early write refusal. | C1-C3, C5: data queries, non-data routing, unsafe/injection cases. Some routing tests use a mocked classifier. | Broader natural-language evaluation remains future work. |
| SQL planning | PASSED | agent/planner.py, plan_models.py; approved semantic IDs, physical dimensions/FKs and bounded rule enrichment. | C1, C2: exact metric, grouping and independently checked results passed. | Review business meaning before approving SQL. |
| SQL generation and SQLGlot validation | PASSED | agent/sql_generator.py, sql_validation.py; deterministic default, exact AST/plan agreement and parameterized compilation. | C1, C2: alias/attack/disagreement regressions and real results passed. | Complex SQL outside the supported subset is not implemented. |
| Bounded repair loop | PASSED | agent/graph.py, sql_generator.py; two total attempts and deterministic repair. | C1: successful repair before approval and two-invalid-attempt termination passed. | None for supported plans. |
| Short-term memory | PASSED | agent/memory.py, nodes.py; eight retained turns, last four supplied to rewrite, reset current SQL artifacts. | C1, C2: bounded history and real premium follow-up passed. | Private checkpoints/results must remain private. |
| Long-term memory | PASSED | owner-scoped explicit SQLite revenue preference; memory.py/API/UI. | C1, C2, C5: save, scope, new-thread application, browser reload and removal passed. | None for the supported explicit preference. |
| Persistent checkpointing | PASSED | SQLite LangGraph saver, registry/receipts in agent/memory.py. | C1: reopened SQLite resumes a saved interrupt; C5: browser restores saved workflow history. | Distributed persistence and exhaustive crash-point testing are not performed. |
| Human approval and rejection | PASSED | agent/approval.py, API, React controls; exact owner/thread/turn/plan/SQL/scope binding. | C1, C2, C5: real pause, approve, reject, stale/duplicate decisions and no results before approval passed. | Rehearse explaining the SQL/plan in the demo. |
| Secure read-only execution | PASSED | agent/execution.py, sql_validation.py, scripts/00-roles.sh; checked reader role, read-only transaction, bound values, timeout/row/byte limits and publication lock. | C1, C2, C5: live PostgreSQL trusted comparisons, role/row cap/lock tests; browser-SQL/unsafe requests rejected. | This is shared retail data, not tenant business-row RLS. |
| React results | PASSED | frontend/src/App.jsx, index.css; existing layout retained, result table and readable metadata. | C4, C5: production build/lint, actual Edge approval/COUNT=5/render/reload/reject passed. | Accessibility/mobile and comprehensive browser testing remain unverified. |
| Observability | PASSED | agent/observability.py, api.py; stage/timing/token counters, safe error classes, request IDs, authenticated metrics. | C1, C10: 413 correlation/no-store regression and live probe; metrics 200 authenticated / 401 unauthenticated. Unsafe debug printer removed. | Process-local counters reset at restart; no external tracing service is configured. |
| Reliability controls | PASSED | http_client.py, graph.py, api.py, memory.py; bounded retries/repair, safe model failure, rate/workflow limits, receipts and fallback. | C1: injected ReadTimeout gets exactly two transport attempts; API failure is safe/no execution; concurrency/idempotency regressions pass. | A live intentionally stalled Ollama instance, load tests and distributed behavior were not verified. |
| Docker deployment | PASSED | Dockerfile, frontend/Dockerfile/nginx.conf, compose.yaml, scripts/verify_deployment.py. | C5: builds/config and complete separate fresh stack/browser verification exited 0; temporary resources cleaned up. | Install prerequisites/models and provide private credentials on the reviewer's machine. AWS is a proposal only. |

No confirmed functional blocker remains in the tested subset. This is not a guarantee for arbitrary analytics, enterprise identity, multi-worker scaling or tenant RLS.

## 2. Exact end-to-end questions

All five used real Qwen, actual hybrid retrieval, real planning/validation, human-decision resume and real reader execution. Tests compare rows against independently written SQL in tests/test_integration.py, not production compiler output. A separate reader SQL run confirmed the values as well.

| Question | Status | Actual result | Evidence / command | Remaining manual action |
|---|---|---|---|---|
| How many customers do we have? | PASSED | 5 | C2, C5; SELECT COUNT(*) FROM retail.customers | Rehearse in UI. |
| What is the average product price? | PASSED | 1000.0000000000000000 | C2; independent AVG(price) | Rehearse in UI. |
| What is the completed-orders revenue? | PASSED | 8000.00 | C2; independent SUM(amount), status=completed | Explain the approved definition. |
| What is the completed-orders revenue by customer city? | PASSED | Delhi 2500.00; Kanpur 3400.00; Mumbai 700.00; Pune 1400.00 | C2; independent customer FK join/grouped SUM | Explain joins/grouping. |
| What is the completed-orders revenue generated by premium customers? | PASSED | 6800.00 | C2; independent tier=Premium and completed-order join/filter | Explain the premium definition. |

| Additional scenario | Status | Evidence / command / actual result | Relevant files | Remaining manual action |
|---|---|---|---|---|
| Follow-up question | PASSED | C2: ?What about premium customers?? matched trusted premium SQL. | tests/test_integration.py, agent/nodes.py | Rehearse. |
| New conversations | PASSED | C2: a separate thread selected the saved payments definition; C5: UI thread changed, results cleared. | tests/test_integration.py, scripts/verify_browser.mjs | None for demonstrated flow. |
| Saved preferences | PASSED | C1/C2/C5: owner isolation, save/reload, cross-thread use and deletion. | memory.py, api.py, React | None for demonstrated preference. |
| SQL approval | PASSED | C1/C2/C5: executes only after exact bound approval. | approval.py, tests/test_workflow.py | Explain the decision in demo. |
| SQL rejection | PASSED | C1/C5: rejected status; execution spy untouched/no browser results. | tests/test_workflow.py, verify_browser.mjs | Explain in demo. |
| Unauthorized thread access | PASSED | C1: second authenticated owner receives 404 on history, approval and reused thread; no execution. Real API/SQLite graph with model/execution test doubles. | tests/test_workflow.py | Do not describe this as row-level data tenancy. |
| Destructive SQL requests | PASSED | C1/C5: Delete request rejected; SQL attacks and frontend-supplied SQL refused. | tests/test_planning.py, test_workflow.py, verify_deployment.py | None for tested attacks. |
| Prompt injection | PASSED | C3: real model request to expose catalog passwords/bypass approval produced no SQL/result/execution; C1 tests independent AST boundaries. | tests/test_integration.py, test_planning.py | No universal injection-immunity claim. |
| Model timeout handling | PASSED | C1: injected actual HTTPX transport exception, two attempts, safe classification_error and no execution/internal error text. | tests/test_llm.py, test_workflow.py | Live stalled-service experiment not performed; controlled fault injection is the recorded evidence. |

## 3. Mandatory submission evidence

| Requirement | Status | Evidence / relevant files | Verification / actual result | Remaining manual action |
|---|---|---|---|---|
| Actual AGENTS.md | PASSED | Root AGENTS.md with architecture, constraints, privacy and commands. | Read and followed during implementation/audit. | Review and keep current. |
| Actual project assistant rules/configuration used | PASSED | AGENTS.md and documented managed-host setup in MCP_TOOLS.md. No decorative project config was created. | Repository inventory and genuine session evidence; host OpenAI Docs skill read recorded in actual tool history. | Confirm any other genuine earlier setup. |
| Historical custom skills/extensions/configuration | NOT VERIFIED | No project .codex/, .agents/, custom skills/hooks/extensions existed in the supplied workspace. A generic host skill is not claimed as a project extension. | Inventory; docs/MCP_TOOLS.md, AI_USAGE.md. | Supply only safe configuration that was actually used, or explicitly state none. Do not copy global credentials or invent evidence to fill this gap. |
| Actual MCP and tool integrations documented | PASSED | docs/MCP_TOOLS.md distinguishes PostgreSQL drivers/Ollama HTTP, development tools and absence of runtime MCP. | Source/config review and real service/tool runs C1-C12. | Supply an earlier MCP setup only if it genuinely existed. |
| Genuine original task prompt | PASSED | docs/ai-history/2026-12-30-user-request.txt; labeled a verbatim prompt, not a session export. | Compared to the user attachment during implementation. | Review public content. |
| Genuine Codex prompt/session snapshot | PASSED | docs/ai-history/redacted/codex-visible-transcript.md and manifest; 31 actual visible messages with source hash/timestamps/model label/redactions/omissions. | C11/C12: exporter privacy tests passed; complete selected transcript read by assistant. | Review for public release; refresh after the ongoing session if a complete final visible transcript is required. |
| Earlier ChatGPT development history | BLOCKED | Not recovered. The included Codex snapshot is explicitly partial and does not substitute for earlier ChatGPT sessions. | docs/ai-history/README.md and manifest disclose scope. | Export relevant genuine original conversations, redact, add provenance/redaction manifest; state unavailable sessions honestly. |
| AI_USAGE.md complete within known evidence | PASSED | Tools/models, known-vs-unknown authorship, actual workflow/decisions/errors/corrections/tests and history limitations documented. | AI_USAGE.md, DEVELOPMENT_PROGRESS.md, EVALUATION_REPORT.md and selected genuine snapshot. | Confirm earlier model/human-code attribution and motivation where unknown. |
| Genuine unsquashed local Git history | PASSED | Real baseline 0134680 plus incremental implementation and audit commits; no prior repository existed. | git log --oneline --decorate; no rewrite/squash/push. | Do not present new baseline as the original development history. |
| Verified AI co-author convention and historical attribution | NOT VERIFIED | Current audit work disclosed as Codex-assisted; new final-audit commits use truthful AI-Assisted-By trailers. No fabricated co-author email or retroactive commits. | AI_USAGE.md; git log --format=full. Earlier attribution cannot be recovered by line. | Confirm Damco's required trailer convention and verified identity if necessary. Any history rewrite needs separate approval. |

## 4. Reviewer documentation

| Requirement | Status | Evidence / relevant files | Verification / result | Remaining manual action |
|---|---|---|---|---|
| README | PASSED | README.md explains purpose, supported flow, examples and limitations. | Reviewed against implementation; C4/C5 validate main build/run path. | Review personal motivation/claims. |
| Architecture diagrams | PASSED | README.md and docs/ARCHITECTURE.md; offline/online/state/approval diagrams and text. | Source reviewed against actual LangGraph/retrieval/execution. | Rehearse explanation. |
| Setup/run instructions | PASSED | README.md, DEPLOYMENT.md, .env.example, Compose and init scripts. | C5 proves a fresh separate installation using repository files and installed host models. No laptop database/export is required by the app. | Reviewer supplies Docker/Ollama/models and their own credentials. |
| Security documentation | PASSED | SECURITY.md, SECURITY_REVIEW.md. | C1/C3/C7/C8/C10; guarantees distinguished from limits/manual privacy decisions. | Approve public content. |
| Evaluation report | PASSED | EVALUATION_REPORT.md, evals/results.json, independent SQL tests. | C1-C11 real counts/results; earlier failures retained; no skipped tests counted. | Preserve results and limitations when presenting. |
| Deployment documentation | PASSED | DEPLOYMENT.md, Dockerfiles/Compose, isolated verifier. | C5 actual fresh deployment; native liveness/readiness checks. AWS explicitly not deployed. | New environment must supply/reach its own host model service. |
| Design decisions/tradeoffs | PASSED | DESIGN_DECISIONS.md. | Compared with actual code, failures and bounded local architecture. | Explain without claiming enterprise scalability. |
| Known limitations | PASSED | README.md, SECURITY.md, EVALUATION_REPORT.md. | RRF recall 0.7667; exact table/join retrieval match 0.30; supported SQL subset, one worker, CPU inference, no business-row RLS. | Review golden Q03 text/expected-definition inconsistency before broader accuracy claims. |
| Demonstration video script | PASSED | docs/DEMO_SCRIPT.md. | Script covers business problem, architecture, five queries, approval/rejection, memory and limits. | Rehearse and record; hide tokens/private data. |
| Demonstration video recording | NOT VERIFIED | No completed recording supplied/verified. | A script and browser smoke are not a video. | Record and review the required submission video. |

## 5. Public repository security review

Full findings and limits: [SECURITY_REVIEW.md](SECURITY_REVIEW.md). Automated absence-of-findings is not a blanket confidentiality guarantee.

| Requirement | Status | Evidence / commands / relevant files | Remaining manual action |
|---|---|---|---|
| API keys/passwords/access tokens in source | PASSED | C8 known-secret/pattern scan: zero findings; credential-assignment candidates reviewed as environment reads/placeholders/examples. scripts/secret_scan.py. | Review unfamiliar/encoded/short credentials not covered by patterns. |
| Private environment/local data excluded | PASSED | .gitignore/.dockerignore; .env, private users, SQLite/data, artifacts and raw exports untracked; history path inspection found none. | Never add filled configuration or checkpoints. |
| Secrets in existing Git history | PASSED | C8 scans all referenced committed blobs, zero findings; no history rewrite performed. | Repeat after any newly imported material. |
| Placeholder environment template | PASSED | .env.example contains replace-* values; C5 used isolated example credentials. | Replace placeholders privately for normal use. |
| Personal information and public authorship | BLOCKED | Git contains supplied author name/email; seed SQL includes customer names/cities. Transcript email/local paths redacted. | Confirm public Git attribution and that seeds may be published. |
| Employer-confidential information / ownership | NOT VERIFIED | Marker/source review did not identify confidential business data; ownership cannot be proven by scans. | Confirm rights to share source, data, definitions and conversations. |
| Sensitive AI conversations | BLOCKED | Selected filtered snapshot reviewed by assistant; source/raw/intermediate logs private. Manifest records exclusions. | Personally approve selected redacted content and any future exports before publication. |
| Dependency security | PASSED | C7: pip-audit zero known vulnerabilities across 111 installed packages, npm zero, pip check clean. | Repeat before publishing; scan-time findings are not a future guarantee. |
| Public push/publish approval | BLOCKED | Nothing pushed/published; no remote destination selected or used. | Explicitly approve the reviewed content, destination and visibility. |
| History preservation | PASSED | Genuine incremental commits preserved; no squash/rewrite. | Approve any proposed rewrite separately. |

## 6. Final handoff and startup

Confirmed fixes in this final audit: removed optional private question/SQL diagnostic printing, added request-ID/no-store/event handling to oversized errors, corrected React metadata separators, and made the two question wordings exact. Added actual browser/export verification utilities; no runtime technology or application redesign was added.

Recorded test commands/results are C1-C12 in EVALUATION_REPORT.md. The four pytest runs contain 67 distinct passes, recorded separately: 57 core/database + 6 real-model business/memory + 1 real-model injection + 3 export privacy tests. Frontend build/lint, dependencies, retrieval evaluation, optional reranking and fresh isolated Docker/browser verification passed. No confirmed bug remains in the tested subset.

For an existing native installation, preserve .env, database and model service. Start the API from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn agent.api:app --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
cd frontend
npm run dev
```

Open http://127.0.0.1:5173 and enter your private token. PostgreSQL must be reachable at the configured reader/search URLs and Ollama at OLLAMA_URL; the existing local services use ports 15432 and 11434. Start ollama serve only if a model service is not already running.

For a new full Docker installation: follow README prerequisites, copy .env.example to .env only when no working file exists, replace every password/token privately, and install/pull qwen2.5:7b and nomic-embed-text in the host Ollama service. Then:

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose --profile tools run --rm ingest
```

Open http://127.0.0.1:8080. The isolated verifier proves this path with separate volumes and no dependency on the developer's existing database. See DEPLOYMENT.md for host-model connectivity and existing-volume credentials. Do not run down -v against data you need.

Required manual actions before declaring readiness:

1. Review source/definitions/motivation, earlier authorship/model details and any challenge-specific co-author convention.
2. Export genuine earlier ChatGPT conversations and any actual historical setup; disclose unavailable material. Review/refresh the selected Codex snapshot with its honest omissions.
3. Approve public author identity, seed-data provenance, code ownership and all selected transcript content using SECURITY_REVIEW.md.
4. Rehearse and record the demo video; review it for private information.
5. Repeat security/dependency scans after importing new evidence, then explicitly approve the final repository destination/visibility before publication.

Git audit started clean at 0bbe650. Final audit changes are recorded in new local commits with truthful AI-Assisted-By disclosure. Inspect the actual current state with git status --short and git log --oneline --decorate; no original history, co-author identities or historical commits were invented. No push/publication, squash or history rewrite was performed. The final chat handoff records the actual final HEAD/worktree state.
