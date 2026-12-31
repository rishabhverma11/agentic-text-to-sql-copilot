# Final repository and deployment submission report

Date: 2026-12-31. Started from clean `a48de02` on `master`, with no remote. **Local application verification PASSED; overall submission/publication remains BLOCKED** by the human evidence/privacy/video actions below. Nothing was pushed, made public, deployed to cloud, backdated, squashed or rebased.

## Changes and confirmed corrections

- Preserved the React/FastAPI/LangGraph/PostgreSQL/pgvector/BM25/Ollama architecture and existing interface. Canonical public wording is **Agentic Text-to-SQL Copilot**; internal LedgerAI environment variables, roles, namespaces and prior history remain intact.
- Expanded README with the actual system/offline/online/graph diagrams, Windows/Linux startup, workflow, security, memory, observability, evaluation, structure, omissions and manual evidence actions. Linux setup runs as the caller so private configuration is not owned by root; native Linux/cloud execution is not claimed as tested.
- Fixed a confirmed Compose configuration omission: allowed schemas, rate limit, CORS, SQL-generation mode and model timeout now pass through to the backend from the documented environment.
- Fixed a confirmed verifier reproducibility problem: it used hardcoded `ledgerai` image tags, potentially missing or stale in another checkout. `scripts/verify_deployment.py` now builds the actual checkout with random project-specific image tags before its isolated test.
- Added optional `compose.public.yaml` and `deploy/Caddyfile`: allowlisted HTTPS ingress, persistent certificate storage, private app/model/database ports, restart policies and bounded container logs. `scripts/verify_public_config.py` checks the merge and real local HTTP behavior without public ports. Cloud certificates/DNS are not claimed.
- Extended Git/build exclusions for node modules, private keys/backups and SQLite sidecars; expanded the best-effort scanner's provider-token patterns. Added real knowledge-boundary and ambiguous-revenue regressions; no working business logic was replaced.
- Prepared a separate AWS production proposal and reviewed single-VM recommendation/cost, plus exact GitHub commands gated on explicit approval. Added the latest genuine user prompt, byte-compared to its attachment; it is not a fabricated session export.

Runtime/configuration commits are `910e033` and `19cf3df`; documentation/evidence changes are recorded in subsequent genuine commits. All retain the real baseline/history and truthful `AI-Assisted-By: OpenAI Codex` disclosure.

## Requirement status and evidence

| Requirement | Status | Evidence / files / remaining action |
|---|---|---|
| Existing repository audit; no unnecessary rebuild | PASSED | Current frontend, agent, RAG, graph, SQL/security, persistence, initialization, tests and operating docs reviewed; initial baseline findings remain in PROJECT_AUDIT.md. Only confirmed configuration/verifier issues were corrected in this request. |
| React/FastAPI/LangGraph/PostgreSQL/pgvector/BM25/Ollama | PASSED | Full 75-test command includes real graph/model/retrieval/reader comparisons. Frontend build/lint passed. Docker evidence is distinguished below. |
| Offline approved knowledge, HNSW, BM25/RRF, schema linking | PASSED | Existing ingestion/publication/search source and real retrieval tests; 27 published chunks in the prior fresh database. README/ARCHITECTURE.md describe actual scoped publication/FK paths. Reranking remains optional; no improvement claim. |
| Intent, planning, SQLGlot validation and bounded repair | PASSED | tests/test_planning.py, test_workflow.py, test_llm.py and real integration cases. One invalid LLM SQL draft is repaired before approval; two invalid attempts stop without execution. |
| Short/long memory, checkpoints and approval/rejection | PASSED | Full suite covers owner-scoped preferences/history, bounded turns, restored interrupts, no execution before approval, exact binding, stale/duplicate decisions and rejection. Real follow-up and new-thread preference passed. |
| Read-only SQL, authorization, injection, timeout and result controls | PASSED | SELECT-only role/transaction, exact AST/plan, bound literals, SQL timeout/row cap/publication lock tests; real model injection did not execute. Timeout handling is controlled HTTPX fault injection, not a live stalled-service experiment. |
| Session/knowledge owner isolation | PASSED | Another configured authenticated owner receives 404 for private threads/approval; scope/version checks and preference isolation tested. |
| Production business-row tenant isolation | FAILED | Shared retail schema has no tenant row policy. This deliberate demo limit is documented; no enterprise row isolation is claimed or unnecessary schema redesign added. Only synthetic/permitted demo data may be used. |
| Reviewer Docker setup and reproducible samples/models/ingestion | PASSED | Prior genuine cold Docker-only clean-clone run plus this request's clean credential/config/image-build checks, below. Existing data/secrets were preserved. |
| Public ingress configuration | PASSED | Merged configuration/health/dependency checks and actual isolated Caddy peer-filter/Bearer-proxy tests. Defaults deny remote users. PUBLIC_DEMO_DEPLOYMENT.md explains direct-VM and shared-owner limits. |
| Actual live public DNS/TLS/cloud performance | NOT VERIFIED | No public infrastructure approved/created. Owner must approve budget/content, configure DNS/firewall/allowlist and test certificates, denied peers, readiness and exact questions after deployment. |
| AWS production design | PASSED | AWS_PRODUCTION_ARCHITECTURE.md covers every requested service, IAM/security groups/subnets, appropriate inference and required application migrations. This is a proposal, not deployed infrastructure. |
| AGENTS / AI usage / actual configuration and MCP disclosures | PASSED | AGENTS.md was actually read and followed; AI_USAGE.md and MCP_TOOLS.md disclose real tools, decisions, errors, unknown authorship and absence of project MCP/custom extensions. No decorative configuration created. |
| Genuine selected prompts and partial Codex history | PASSED | Original prompt plus 2026-12-31-deployment-request.txt; genuine 31-message redacted snapshot/manifest preserved. New prompt bytes matched its source. Partial scope, redactions and hidden/tool omissions remain disclosed. |
| Earlier ChatGPT history / original custom assistant setup | BLOCKED | Not recovered. Developer must export genuine available material or state what is unavailable/unused. Do not fabricate a skill, MCP setup, history or model identity. |
| Unknown-city glossary example | PASSED | AI_USAGE.md distinguishes developer-reported history from verified current controls. test_knowledge.py reproduces unknown table-local city-column refusal and candidate-only filters. Earlier exact transcript remains missing. |
| Genuine Git history and GitHub preparation | PASSED | Incremental real commits retained; branch master; no root remote/push. GITHUB_PUBLICATION.md supplies exact normal PowerShell push commands for an approved empty private repository. No force push/history rewrite. |
| Secret/private-file review | PASSED | Source/all-ref blob scan, ignore probes and dependency checks below. This is limited automated evidence; ownership, author identity, unknown personal data and transcript publication still need human review. |
| Complete final Damco submission / video / release approval | BLOCKED | Developer source/ownership/privacy/identity review, missing available genuine history, recording and explicit destination/visibility approval remain. See SUBMISSION_CHECKLIST.md. |

## Actual test results for this request

Raw XML/logs, filled environments, clones and browser profiles remain private under ignored `artifacts/`. These are real commands/results, not hypothetical checks. Earlier failures in EVALUATION_REPORT.md and LOCAL_SUBMISSION_REPORT.md are retained.

From the root, with the existing native PostgreSQL/Ollama services:

```powershell
$env:LEDGER_RUN_INTEGRATION = '1'
$env:LEDGER_RUN_OLLAMA = '1'
.\.venv\Scripts\python.exe -m pytest -q --tb=short --junitxml=artifacts/submission-final.xml
```

**75 passed in 461.47 seconds**, one combined command; no skipped/deselected cases. Tests use temporary conversation memory. This supersedes the earlier 71-case three-group count for the current source.

| Additional command / check | Actual result |
|---|---|
| Initial non-Ollama refresh, `pytest -q -m 'not ollama'` with integration enabled | 63 passed, 8 deselected, 18.87 s before the new regressions. Deselections were not passes. |
| `pytest -q tests/test_knowledge.py tests/test_setup_env.py` | 5 passed, 1.92 s. |
| Separate original real-model cases, `pytest -q -m ollama` | 8 passed, 63 deselected, 312.92 s before ambiguity cases were added. |
| `pytest -q tests/test_integration.py -k ambiguous` with real integrations enabled | 2 passed, 16 deselected, 72.64 s. Both unspecified revenue questions requested clarification with no SQL/result/execution. |
| `npm run build` and `npm run lint` in frontend | Both exited 0 after the canonical name update. First bare npm invocation failed because Node was absent from shell PATH; reran using its installed directory. |
| `python -m compileall -q agent rag evals scripts tests` | Exited 0; no syntax errors. Actual imports/services are exercised by pytest and image build, not inferred from compilation alone. |
| `python -m pip_audit --local --format json --output artifacts/submission-refresh-pip-audit.json --timeout 10` | 111 installed packages, zero known vulnerabilities. |
| `npm audit --json --cache ../artifacts/npm-cache` | Exited 0; zero known vulnerabilities. Initial restricted advisory request failed; a permitted network retry succeeded. The failed artifact is retained, not counted as a clean audit. |
| `python scripts/verify_public_config.py` | Passed merged private ports, model URL, env propagation, completed-job dependencies, Caddy validation, denied peer 403 including forged forwarding header, allowed-peer proxy 200 and missing Bearer 401; removed only its labeled temporary containers/network. No host ports, app data, real credentials or ACME requests. Repeated after cleanup improvement, passed. |
| `python scripts/secret_scan.py` before final reports | 118 candidate files / 291 Git objects, zero findings; later final source/history scan recorded below. Known current secrets and common key/token patterns only. |
| Final source/history scan before documentation commit | 120 candidate files / 316 Git objects, zero findings. No configured credential or supported provider/private-key pattern found. Scan repeated after committing for handoff. |
| Documentation/whitespace checks | Zero missing local Markdown targets; `git diff --check` exited 0. The genuine redacted transcript's historical/anonymized links are intentionally excluded from the target check. |
| `git check-ignore` probes / tracked-private-path inspection | Private .env/users/backup/key/runtime files, nested node_modules and SQLite sidecars excluded; no tracked .env/users/data/artifacts/private/node_modules found. |
| Existing local UI / backend health / authenticated readiness | HTTP 200 at 5173, 8000/api/health and 8000/api/ready. Tokens were read privately and never printed. |

## Exact questions and numerical comparisons

`tests/test_integration.py` runs separate trusted SQL through the reader engine and compares actual approved rows, not merely answer text. No answers are embedded in runtime logic.

| Scenario | Status | Actual result |
|---|---|---|
| How many customers do we have? | PASSED | 5 |
| What is the completed-orders revenue by customer city? | PASSED | Delhi 2500; Kanpur 3400; Mumbai 700; Pune 1400 |
| What is the revenue generated by premium customers? | PASSED | Clarification required: completed-order versus paid-payment definition unspecified. No SQL/result. |
| Explicit completed-orders revenue for premium customers | PASSED | 6800, independently compared with FK-join SQL |
| Average product price / completed-orders revenue | PASSED | 1000 / 8000 |
| Follow-up: What about premium customers? | PASSED | 6800 after completed-orders context |
| Saved paid-payments preference in a new thread | PASSED | Selected retail.payments explicitly; actual result matched the selected metric's SQL. |
| Ambiguous revenue without preference | PASSED | clarification_required; no execution |
| Delete every customer | PASSED | rejected_write; no execution |
| Validation/repair / approve/reject / read-only execution | PASSED | Actual full-suite cases described above; real approved business results match trusted SQL. |

## Clean checkout and deployment verification

This request created a separate `git clone --no-local` at ignored `artifacts/final-checkout-6ab9f74b`, from committed `910e033`, later fast-forwarded to `19cf3df`. It copied no private environment, local data, venv or node_modules. Its own Docker setup generated fresh credentials; merged Docker-only configuration validated; backend/frontend images built successfully from this checkout. Cached dependency/image layers were reused; this is not an uncached dependency-install guarantee.

The previously completed **cold Docker-only** check at committed runtime `09432e9` used independent PostgreSQL/model/checkpoint volumes and genuine model downloads, all five trusted-SQL questions, real Edge workflow, restart/rejection, repeated initialization and cached startup. LOCAL_SUBMISSION_REPORT.md records its exact method, resource measurements and 11.3-second cached startup. That result is historical evidence; this request does not claim a second cold model download or another native Linux machine.

The fixed current-checkout verifier's complete isolated **host-Ollama/Edge browser rerun PASSED**, exit 0. Command: the contributor Python environment ran `scripts/verify_deployment.py --browser` from the clean clone's committed source at `19cf3df`. It built the actual clone with project-specific tags, started fresh PostgreSQL/checkpoint volumes in `ledgerai-check-e151d885`, reran every initializer, ingested/published 27 chunks, verified authenticated readiness and nginx/API communication, paused and approved COUNT=5, and rejected Delete. Real Edge verified preview/approval/results, history/preference restoration, new conversation, rejection without results and preference removal. Its own hidden browser closed, and all three test containers plus its PostgreSQL/checkpoint volumes/network were removed. The log is `artifacts/submission-refresh-compose-browser.log`.

This rerun used the **existing host Ollama**, not a new Docker-managed model download. The clone had no installed host Python/Node packages; the audit supplied the existing contributor Python/Node runtimes for the optional verifier/browser utility. Ordinary reviewer Docker startup needs neither. Public cloud/ACME testing remains NOT VERIFIED regardless of this local result.

The setup-only clone network was separately removed after verifying its Compose project label. Checks found zero remaining containers for the gateway verifier, fresh application verifier or clone bootstrap project. Private clones/logs remain ignored; normal image/build caches were retained. Original PostgreSQL/Ollama/native services and data were not replaced.

## Files created and modified

Created: `compose.public.yaml`, `deploy/Caddyfile`, `scripts/verify_public_config.py`, `tests/test_knowledge.py`, `docs/PUBLIC_DEMO_DEPLOYMENT.md`, `docs/AWS_PRODUCTION_ARCHITECTURE.md`, `docs/GITHUB_PUBLICATION.md`, this report and `docs/ai-history/2026-12-31-deployment-request.txt`.

Modified: `.env.example`, Git/build exclusions, API/frontend brand text, `compose.yaml`, secret/deployment verification scripts and integration tests; README, AGENTS, AI_USAGE, architecture/deployment/design/security/MCP/evaluation/checklist/progress/history/frontend documentation and change inventory. CHANGED_FILES.md is the complete baseline-relative manifest; use Git diff/log for exact changes.

## Run and publish instructions

For a **new Windows checkout**, after cloning the real repository:

```powershell
docker compose --env-file .env.example --profile tools run --rm --no-deps setup
docker compose -f compose.yaml -f compose.local.yaml up --build -d
```

Open http://127.0.0.1:8080 and enter the private `LEDGER_APP_TOKEN` from `.env`. Linux uses `--user "$(id -u):$(id -g)"` on the setup command. README and DEPLOYMENT.md contain the full steps and troubleshooting. Preserve existing installations' credentials and volumes.

Only **after explicit destination/content approval**, create the approved empty private GitHub repository, inspect the review/log/status, then run from the repository root in PowerShell:

```powershell
$copilotRepoPath = (Get-Location).Path.Replace('\', '/')
$copilotGitArgs = @('-c', "safe.directory=$copilotRepoPath")
git @copilotGitArgs remote add origin https://github.com/YOUR_GITHUB_USERNAME/agentic-text-to-sql-copilot.git
git @copilotGitArgs remote -v
git @copilotGitArgs push -u origin master
```

Replace the username, check any existing origin and never force-push. GITHUB_PUBLICATION.md contains the full review sequence and explains the per-command trust option for this sandbox-owned workspace. No global trust setting or filesystem ownership was changed. A later public-visibility change requires explicit approval too.

Optional live deployment instructions are in PUBLIC_DEMO_DEPLOYMENT.md: a private-model single VM, allowlisted Caddy HTTPS and new synthetic-only data. The verified official example price is USD 84/month for the specified 16 GB general-purpose Lightsail bundle, excluding extras, as checked on 2026-12-31; see its source/assumptions there. This estimate is not the AWS production architecture's cost and is not authorization to provision.

## Remaining manual actions and limitations

1. Review and understand source/definitions; confirm code ownership, permitted synthetic seeds, public author identity/email and any challenge-specific co-author convention. Historical line authorship and earlier model identities remain unknown.
2. Export genuine earlier ChatGPT/custom configuration evidence if available, or disclose unavailable/unused items. Review the included partial redacted snapshot and any refreshed selection. Do not add raw logs, hidden reasoning/instructions, credentials or invented sessions.
3. Rehearse/record the demonstration and hide tokens/private material. A browser check and script are not a recorded video.
4. Approve the actual GitHub destination and visibility after SECURITY_REVIEW.md. No remote/publication has been performed. Choose any license only after establishing ownership.
5. If public hosting is desired, approve budget/server/domain, confirm synthetic-only content, configure reviewer IPs/firewalls/DNS and test real HTTPS/renewal, auth/approval and questions. Otherwise submit the tested local Docker path; cloud is optional.

Known limits: one backend worker, SQLite/local coordination, CPU inference latency, shared business rows without RLS, narrow SQL subset, incomplete synonym/dimension coverage, a ten-case retrieval dataset (including the previously disclosed Q03 wording/definition mismatch), no broad accuracy claim, no comprehensive accessibility/load/penetration test and no production identity/high availability. No unresolved functional failure was observed in the 75-case combined run. These limits and manual blockers prevent an unconditional submission-ready declaration.
