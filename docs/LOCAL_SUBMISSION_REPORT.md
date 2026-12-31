# Local submission preparation

Date: 2026-12-31. This report records the current review separately from earlier runs. The review started from clean commit fa3a6a7. No paid cloud infrastructure, public push or history rewrite is authorized or performed.

## Current verification

| Check | Actual result so far |
|---|---|
| Core/live PostgreSQL: LEDGER_RUN_INTEGRATION=1; python -m pytest -q -m 'not ollama' --tb=short --junitxml=artifacts/local-review-core.xml | 60 passed, 7 deselected, 22.81 seconds. |
| Environment bootstrap: python -m pytest -q tests/test_setup_env.py --tb=short --junitxml=artifacts/local-review-setup.xml | 3 passed, 1.07 seconds. Independent URL-safe values, no credential output, existing-file preservation and incomplete-template refusal verified. |
| Frontend: npm run build; npm run lint | Both exited 0. |
| Combined Docker configuration | docker compose --env-file .env.example -f compose.yaml -f compose.local.yaml config --quiet exited 0. |
| Fresh native Ollama test group, before correction | 3 failed, 4 passed, 63 deselected, 215.10 seconds. Monetary-value questions were incorrectly classified as knowledge queries (two business cases and the initial follow-up case). No SQL executed for those failures. |
| Corrected native Ollama group: LEDGER_RUN_OLLAMA=1; python -m pytest -q -m ollama --tb=short --junitxml=artifacts/local-review-ollama-corrected.xml | 8 passed, 63 deselected, 494.84 seconds. All five business values, follow-up/preferences, injection and explicit knowledge routing passed. |
| Dependency audits | pip-audit and npm audit reported zero known vulnerabilities. |
| Source/history secret scan before final documentation | 111 candidate files / 267 Git objects, zero findings. Scanning is limited and does not replace manual privacy review. |
| Clean-checkout Docker/model/bootstrap test | NOT VERIFIED yet; official model-server image download and test preparation in progress. |

Raw run artifacts stay in ignored artifacts/. Final counts and any corrections will be recorded after execution, not predicted.

The confirmed intent bug was corrected by distinguishing metric-value requests from explicit definition/meaning/formula/schema questions in the existing classifier prompt. This does not hardcode business answers or bypass validation. The additional real definition-routing regression and the complete corrected model group passed. Across three recorded passing groups, 71 distinct tests passed (60 core/database, three bootstrap and eight real-model); this is not a claim that a single 71-test command was run. The earlier failed run is retained above.

## Changes under review

- Docker-only compose.local.yaml uses the existing Ollama technology in a private service, persistent model cache, explicit model-download job and approved ingestion before backend startup. The base host-Ollama/native workflow is retained.
- scripts/setup_env.py creates private random credentials from .env.example and refuses to replace an existing .env. The setup service runs it with Docker, avoiding a host Python requirement.
- README prioritizes the exact reviewer path and states what is implemented, left out, AI-assisted and not yet verified. LEDGER_HTTP_PORT permits a separate localhost port without changing source.
- Database initializers remain idempotent and do not overwrite existing role passwords/seed values. The supplied approved definitions are reused; no definition was automatically approved.

The container model volume follows [Ollama's Docker setup](https://docs.ollama.com/docker). Startup uses health/completed-job dependencies documented by [Docker Compose](https://docs.docker.com/compose/how-tos/startup-order/).

## Mandatory evidence and remaining actions

AGENTS.md contains actual instructions used during this review. AI_USAGE.md and MCP_TOOLS.md distinguish the actual host tools, generic managed skill, runtime HTTP/drivers and absence of project/runtime MCP. No unused custom configuration, skills or extensions were invented. Earlier historical configuration is unverified.

A genuine 31-message redacted Codex snapshot and provenance/omission manifest exist under docs/ai-history/redacted/. It is partial, excludes hidden reasoning/instructions/tools/internal reviews, and does not replace missing earlier ChatGPT exports. Earlier code/model attribution remains unknown where no evidence exists. Real Git history is retained; AI assistance is disclosed truthfully without invented co-author addresses.

Manual actions remain: developer source/definition review, earlier genuine AI exports/configuration if available, public author/seed-data/ownership/transcript approval, any required co-author convention, and demo rehearsal/recording. Public release still requires explicit approval. See SUBMISSION_CHECKLIST.md and SECURITY_REVIEW.md.
