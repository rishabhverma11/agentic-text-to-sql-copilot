# Security guarantees and limitations

The optional `compose.public.yaml` adds a direct-VM Caddy HTTPS gateway with a required source-IP allowlist and removes the frontend host port. It must be combined with both local Compose files. Application Bearer authentication/approval still applies. See PUBLIC_DEMO_DEPLOYMENT.md for invite-only shared-owner limits and unverified cloud/TLS steps; no internet-facing service has been launched here.

## Trust and identity

The default `LEDGER_APP_TOKEN` maps to the server's configured tenant/access group/user. Optional `LEDGER_USERS_FILE` is a private JSON list with `token`, `tenant`, `group`, `user_id`. Store it outside the repository or in ignored `config/users.json`. Example shape only:

```json
[{"token":"replace-random-token","tenant":"retail_demo","group":"analyst","user_id":"analyst-one"}]
```

Clients cannot select an authorization scope. Constant-time token comparison authenticates each request. Conversation ownership is persisted independently of the checkpoint UUID. Checkpoint and preference namespaces derive from all three owner attributes. Unauthorized thread access returns 404, including approval/resume attempts. Original single-owner checkpoints can be adopted only by that same configured owner. Rotate tokens through private configuration and restart the local backend. This is a demonstration of token authentication, not a complete enterprise identity system.

## Knowledge and prompt boundaries

Only manually approved configuration can be ingested. Version publication follows complete dense storage and sparse validation. Retrieval and targeted rule lookups use the same tenant/group/version; publication changes invalidate pending queries. An embedding digest mismatch fails closed. Retrieved documents, questions, previous turns and database contents are untrusted data. System prompts instruct models not to follow embedded instructions; structured output alone does not make prompt injection impossible. The independent column, rule, FK and SQL checks constrain executable behavior. Human approval does not bypass those checks.

## SQL execution boundary

- One SELECT, physical schema-qualified approved tables, explicit aliases and qualified named columns.
- Exact metric, dimensions, filter literals/operators and FK join relationships must agree with the validated plan. Unsupported functions, writes, CTEs, unions, locks and SELECT * are refused; approved COUNT(*) is permitted.
- Aggregations reject fanout and unproven target uniqueness. Unsupported semantics produce clarification or a safe failure.
- Approval binding includes exact owner/thread/turn/question/plan/SQL/scope; stale and altered requests fail. Extra frontend SQL fields are rejected.
- Execution requires approval, repeats publication/physical schema/SQL checks and recompiles only the saved plan with bound values. A shared PostgreSQL advisory transaction lock holds publication fixed until the reader query finishes; ingestion uses the matching exclusive lock.
- A dedicated reader URL is used; an administrative URL fails role checks. The role must not be superuser, create roles/databases, bypass RLS, own business tables or hold business-table write grants. The transaction is explicitly read-only in addition to database grants.
- Default timeout is 5 seconds, max returned rows 100 (configurable up to 1,000), SQL size 4,000 characters, response payload 1 MB. One extra row detects truncation. Decimal values remain exact strings; NULL and dates serialize safely.

No tenant-specific business-data column exists in the retail demo. Business rows are shared. Metadata scope and conversation isolation **do not** imply row-level tenant isolation. A production tenant dataset requires explicit tenant columns/policies, a non-bypass RLS role and tests against that actual schema.

## Local reliability controls

One backend worker, one nonblocking workflow lock and an in-memory authenticated-owner rate limiter (default 30 mutations/minute). These are process-local controls. Transport failures and HTTP 429/502/503/504 get at most one retry with exponential backoff and jitter. Invalid model output, input errors, authorization and SQL validation errors are not network-retried. SQL generation allows two total attempts. Optional reranking degrades to RRF; required retrieval fails closed.

SQLite checkpoints, preferences, conversation registry and execution receipts survive restarts. Durable claims prevent replay after an uncertain execution outcome. A new question cannot approve an old plan. Separate backend instances require distributed ownership/idempotency/locking and shared PostgreSQL persistence before horizontal scaling.

## Browser, files and logs

Default deployment exposes only localhost frontend/PostgreSQL ports; nginx proxies the backend. CORS is disabled for cross-origin access unless explicit allowed origins are configured. Use HTTPS, managed identity and appropriate network controls before remote exposure. The access token stays in React memory; thread IDs in localStorage carry no authority. React escapes content; no raw HTML rendering is used. Errors contain safe messages and request IDs, not tracebacks.

Standard structured logs contain request/thread IDs, stage, status, measured duration, error class, retry count and actual token usage when Ollama returns it. They exclude prompts, tokens, credentials, SQL values and result rows. The final audit removed the old optional question/SQL debug printer, including when the legacy LEDGER_DEBUG_SQL flag is set. Oversized-request responses now carry request IDs and no-store headers as well. Metrics are process-local and authenticated. No paid telemetry exporter is enabled.

`.env`, user token files, local memory, artifacts and raw exports are ignored by Git and excluded from Docker build contexts. `scripts/secret_scan.py` checks known configured secret values and a few credential patterns in candidate files and committed blobs; this best-effort scan does not prove absence of every possible secret. Manually review `git diff`, exports and screenshots before publishing. Audit dependencies with pip-audit/npm audit; results are time-specific, not a future vulnerability guarantee.

The selected files in docs/ai-history/redacted are filtered visible text, not raw logs. Their manifest discloses redactions, omitted tools/hidden records and the snapshot boundary. They have been inspected by the assistant; the developer must approve public release. See SECURITY_REVIEW.md for current findings and remaining decisions. Local Git commits do not authorize a push or publication.
