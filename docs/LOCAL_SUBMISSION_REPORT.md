# Local submission preparation

Later final deployment/documentation request: [FINAL_SUBMISSION_REPORT.md](FINAL_SUBMISSION_REPORT.md) records the combined 75-test run, current clean-clone image/browser verification, optional allowlisted HTTPS configuration and separate AWS proposal. The results below are the preserved earlier Docker-only cold-start evidence.

Date: 2026-12-31. The review started from clean commit fa3a6a7. The local application/startup checks below passed; final submission still needs the manual evidence/privacy/video actions listed at the end. No paid cloud infrastructure, push, squash or history rewrite was performed.

## Completed work

| Requested task | Status | Evidence / relevant files / remaining limit |
|---|---|---|
| 1. Review existing code without unnecessary replacement | PASSED | Read the existing Python/React/RAG/graph/security/startup code and contributor instructions. Preserved the stack and UI. The only functional correction was the confirmed intent-classification bug described below. |
| 2. Verify React, FastAPI, LangGraph, PostgreSQL/pgvector, BM25 and Ollama | PASSED | Native real-model tests plus actual clean Docker API workflow exercised retrieval, structured planning, SQLGlot, approval and reader execution. Frontend production build/lint passed; browser check recorded below. |
| 3. Simplify local startup | PASSED | compose.local.yaml adds the existing Ollama technology as a private local service. Model setup and approved ingestion must complete before backend startup. The base host-Ollama/native path is retained. |
| 4. Reproduce initialization, samples, models and knowledge | PASSED | First clean start downloaded models into a new named volume, initialized roles/seed tables/pgvector, and published all 27 approved chunks. Repeated initialization preserved every table count and trusted numeric result. Cached startup completed in 11.3 s in this run. |
| 5. Safe environment example | PASSED | .env.example has placeholders. scripts/setup_env.py generates five independent URL-safe secrets privately, prints none, and preserves existing .env. Repeating the actual Docker setup command left the file byte-for-byte unchanged. |
| 6. Verify end-to-end behavior | PASSED | All five exact questions and follow-up matched separate reader SQL. Paid-payment preference selected the payments metric in a new thread. Restart restored pending approval; rejection returned no results. Unsafe Delete request was rejected; definition routing and authentication were checked. |
| 7. Run tests / report actual results | PASSED | Three passing groups contain 71 distinct pytest cases, recorded below. The earlier 3-failure model run is preserved and its correction verified. No skips/deselections are counted as passes. |
| 8. Concise reviewer README | PASSED | README.md covers the problem, built/omitted behavior, exact Docker commands, AI use/checks, limits, next steps and required manual evidence. Primary run path requires no host Python/Node/Ollama. |
| 9. Mandatory AI evidence/configuration review | BLOCKED | Actual AGENTS.md, AI_USAGE.md, MCP disclosures and genuine partial Codex export exist and were reviewed. Earlier ChatGPT exports/configuration/authorship and public-release review remain incomplete; no evidence was invented. |
| 10. Preserve real history | PASSED | Real baseline and incremental commits retained. New local commits disclose AI assistance. No retroactive commits, invented co-author addresses, rebase or squash. |
| 11. Ignore/review private files | PASSED | .env, user tokens, data, artifacts and raw exports excluded. Added SQLite/sidecar exclusions in Git/build contexts. Explicit check-ignore probes and best-effort source/history scan passed. Human ownership/PII review remains required. |
| 12. Test clean checkout | PASSED | Independent git clone --no-local under ignored artifacts; no copied .env, host dependencies, data or user-token file. Used only the clone's private generated configuration and fresh Docker database/model/checkpoint volumes. Exact startup succeeded. |

## Actual tests and checks

These are separate runs. Raw XML/logs remain private in ignored artifacts/; this report is the shareable result summary.

| Command / check | Actual result |
|---|---|
| LEDGER_RUN_INTEGRATION=1; python -m pytest -q -m 'not ollama' --tb=short --junitxml=artifacts/local-review-core.xml | 60 passed, 7 deselected, 22.81 s. |
| python -m pytest -q tests/test_setup_env.py --tb=short --junitxml=artifacts/local-review-setup.xml | 3 passed, 1.07 s in the initial run; a later template-change rerun also passed. Random/private values, dotenv URL expansion, no output leakage, existing-file preservation and missing-template-key refusal. |
| Initial LEDGER_RUN_OLLAMA=1; python -m pytest -q -m ollama --tb=short --junitxml=artifacts/local-review-ollama.xml | 3 failed, 4 passed, 63 deselected, 215.10 s. Two revenue-value cases and the initial follow-up question were misclassified as knowledge queries. No SQL executed for those failures. |
| Corrected same model command, XML local-review-ollama-corrected.xml | 8 passed, 63 deselected, 494.84 s. Five business cases, follow-up/preferences, real injection and explicit definition regression. |
| In frontend/: npm run build; npm run lint | Both exited 0. |
| python -m pip_audit --local --format json --output artifacts/local-review-pip-audit.json --timeout 10 | 111 installed packages; zero known vulnerabilities. |
| In frontend/: npm audit --json | Zero known vulnerabilities. |
| python scripts/secret_scan.py, before final documentation | 111 candidate files / 267 existing Git objects; zero findings. Repeat after final commits/imported evidence. This limited scan is not a confidentiality guarantee. |
| Git ignore probes | .env, config/users.json, data/checkpoints.sqlite, out-of-data SQLite/sidecars, artifacts/clone/.env and raw exports all ignored; .env.example included. |
| Documentation link check | Zero missing local targets. Historical redacted transcript links remain intentionally anonymized. |
| Combined config: docker compose --env-file .env.example -f compose.yaml -f compose.local.yaml config --quiet | Exited 0. |
| Clean-clone credential setup | Exited 0, created private random .env; repeated command exited 0 and preserved its complete hash. No credential values printed. |
| Cold Docker startup: docker compose -f compose.yaml -f compose.local.yaml up --build -d | Exited 0. Fresh role/sample/vector initialization, independent model downloads, model-setup/ingest exit 0, backend/frontend started and authenticated readiness 200. |
| Same startup with cached models/current committed scripts | Exited 0 in 11.3 s. Logs: Model available for both models; knowledge version already exists; BM25 publication validated. No model pull was needed. |
| Clean Docker API workflow | Passed all five SQL comparisons, follow-up, new-thread paid-payment preference, backend-restart checkpoint restore, rejection, unsafe-write refusal, explicit definition answer and invalid-token history 401. Repeated role/schema/seed scripts preserved all counts and trusted values. |
| Real Edge browser against this Docker stack | Passed SQL preview/no early results, approval, COUNT=5 table, saved history/preference reload, new conversation, rejection without results and preference removal. The helper closed its own hidden browser. |

The classifier correction clarifies that metric-value requests are data queries and explicit meaning/definition/formula/schema questions are knowledge queries. It does not hardcode answers or bypass SQL checks. A new real definition-routing test protects the distinction. All other working application logic was retained.

The 71 distinct passing pytest cases are 60 core/database + 3 bootstrap + 8 real-model cases across three groups. This is not a claim that a single 71-test command ran. PostgreSQL/model tests are opt-in; default-run skips are not passes.

## Independent numeric results

The model tests use independently written SQL in tests/test_integration.py. The clean Docker audit also ran separate reference SQL through its actual ledger_reader connection and compared every approved result at runtime.

| Exact question | Verified result |
|---|---|
| How many customers do we have? | 5 |
| What is the average product price? | 1000.0000000000000000 |
| What is the completed-orders revenue? | 8000.00 |
| What is the completed-orders revenue by customer city? | Delhi 2500.00; Kanpur 3400.00; Mumbai 700.00; Pune 1400.00 |
| What is the completed-orders revenue generated by premium customers? | 6800.00 |

The premium follow-up also returned 6800.00. The saved paid_payments preference returned 8000.00 and explicitly selected retail.payments; the check does not rely on its coincidentally equal total. Definition questions returned approved knowledge without SQL/results. Invalid authentication returned 401 in Docker; the core API suite separately verifies another valid owner's thread access returns 404.

## Clean-checkout method and resources

The private audit checkout was artifacts/reviewer-checkout-5585597e, created with git clone --no-local from the actual committed repository. It advanced from the bootstrap commit through the classifier fix and cache/privacy commit 09432e9 using fast-forward only. Final documentation changes do not alter runtime code. There is no public remote URL invented for this audit.

COMPOSE_PROJECT_NAME=reviewer5585597e selected a distinct temporary project. The README setup and startup commands ran from that checkout with its generated .env. No .venv, node_modules, data directory or private user-token file existed there. Fresh PostgreSQL/checkpoint/model volumes were used; models were downloaded from the registry rather than copied from host Ollama. Only localhost port 8080 was exposed. The native installation and its existing volumes/services were not used by the Docker app.

Environment: Windows Docker Desktop/Linux containers; Compose v5.6.0; 8 Docker vCPUs and about 7.65 GiB reported memory; pgvector/pgvector:0.8.0-pg16; official ollama/ollama:0.40.16. Runtime models qwen2.5:7b and nomic-embed-text:latest. The latter's installed digest and document-prefix version produced published knowledge version b83650c6d975ce0436c56223d7e1433efd9d737025a26a35834cf496be2debff (5 schema, 10 semantic-layer, 12 glossary chunks).

The first setup downloaded the model-server image and approximately 4.7 GB planning / 274 MB embedding weights. Several GB of storage, network access and adequate Docker memory are required initially. Ollama used about 5.26 GiB during a query in this run. First three observed question-to-approval workflows took 64.88, 100.83 and 64.22 s; their approval/execution resumes took 0.22, 0.36 and 0.10 s. These are local observations under concurrent laptop workloads, not latency or throughput promises. Follow-ups add context-resolution work. GPU use and other hosts were not tested.

The private audit driver also restarted only the test backend, restored the saved approval binding and rejected it. It reran role/schema/seed initializers and compared every table count and reference result before/after. The cached-startup check reused the same installation and proved idempotence; it is not a second cold model download.

The private API and browser audits completed. The test checkout stayed clean apart from ignored private artifacts/configuration. All six temporary containers and the project's disposable PostgreSQL/checkpoint/model volumes/network were removed after verifying the project label/name; zero test containers remain. No original installation volume or service was targeted. The existing native backend was separately identified by its project launcher and restarted with the verified classifier fix, preserving its database, memories, Ollama and frontend.

The container model volume follows [Ollama's Docker setup](https://docs.ollama.com/docker). Startup uses health/completed-job dependencies documented by [Docker Compose](https://docs.docker.com/compose/how-tos/startup-order/).

## Exact reviewer commands

After cloning the supplied repository URL into a new directory:

```sh
docker compose --env-file .env.example --profile tools run --rm --no-deps setup
docker compose -f compose.yaml -f compose.local.yaml up --build -d
```

Open http://127.0.0.1:8080 and enter LEDGER_APP_TOKEN from your private local .env. To inspect or stop:

```sh
docker compose -f compose.yaml -f compose.local.yaml ps -a
docker compose -f compose.yaml -f compose.local.yaml logs --tail 50 model-setup ingest backend
docker compose -f compose.yaml -f compose.local.yaml stop
```

Do not replace an existing installation's credentials or delete volumes you need. See DEPLOYMENT.md for native/host-Ollama development and existing-volume handling.

## Mandatory evidence and remaining manual actions

- AGENTS.md contains actual project instructions used in this work. Runtime settings/Compose configuration are genuine; no decorative assistant configuration was created.
- AI_USAGE.md records known tools/models, unknown earlier attribution, actual AI-assisted decisions/errors/corrections and tests. The application uses local Ollama HTTP/PostgreSQL drivers, not runtime MCP. MCP_TOOLS.md honestly inventories the actual host tools/generic managed skill and absence of project MCP/custom extensions.
- docs/ai-history/redacted contains a genuine 31-message visible Codex snapshot with source hash, timestamps, observed model label, redactions and omissions. It excludes private reasoning/instructions/tools/account metadata/internal reviews. It is partial, not earlier ChatGPT history or the completed current review. No fabricated export was added.
- Real baseline/incremental history is preserved. New commits disclose AI assistance without inventing co-author emails or recreating historical commits. Nothing was pushed or published.

Before submission, the developer must review source/definitions and unknown earlier authorship/model details; export genuine earlier ChatGPT sessions and actual historical configuration if available (state unavailable material honestly); review/refresh the selected redacted snapshot if a fuller visible record is required; confirm public author identity, seed-data permissions, code ownership and any challenge-specific co-author convention; and rehearse/record the demo. Public release requires explicit approval after SECURITY_REVIEW.md. Do not copy global credentials/configuration wholesale or hidden reasoning into exports.

Known limits remain: one worker, local SQLite/locks/rate limits, CPU model latency, shared retail rows without tenant RLS, narrow SQL subset, imperfect retrieval/dimension handling, small evaluation set and no comprehensive accessibility/load/production-identity testing. Cloud hosting is optional and was not deployed. See SUBMISSION_CHECKLIST.md for the earlier detailed requirement inventory; this report is the latest local-run evidence.
