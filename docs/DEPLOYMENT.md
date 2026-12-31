# Deployment

For the current reviewer guide, use README.md. Optional public hosting is documented separately in [PUBLIC_DEMO_DEPLOYMENT.md](PUBLIC_DEMO_DEPLOYMENT.md), with `compose.public.yaml` applied after both local files. Its gateway checks do not establish live cloud/TLS readiness. The detailed [AWS production proposal](AWS_PRODUCTION_ARCHITECTURE.md) is not deployed.

## Docker-only reviewer path

For a new checkout, use the primary README commands:

```sh
docker compose --env-file .env.example --profile tools run --rm --no-deps setup
docker compose -f compose.yaml -f compose.local.yaml up --build -d
```

Only Git and Docker/Compose are required on the host. setup creates private random .env values without overwriting a working file. The local override runs Ollama with a named model-cache volume, pulls the configured planning/embedding models, ingests the supplied approved knowledge, then starts the backend/frontend. PostgreSQL and Ollama have no host ports in this mode; only the localhost frontend port is published. Model setup and ingestion are one-shot jobs expected to exit 0. LEDGER_HTTP_PORT changes the default 8080 binding.

On Linux, use `docker compose --env-file .env.example --profile tools run --rm --no-deps --user "$(id -u):$(id -g)" setup` for user-owned mode-0600 configuration. Do not source `.env` as a shell script; Compose/python-dotenv read it, including native URL interpolation and space-separated optional CIDRs.

This does not replace an existing installation. Keep its passwords/volumes and use its original native or host-Ollama workflow below. A changed environment value does not rotate existing PostgreSQL role passwords. For reviewer verification, always choose a separate checkout/Compose project and fresh volumes. See LOCAL_SUBMISSION_REPORT.md for the actual clean-start results and any unresolved limitations.

The first start requires network access and several GB of downloads/storage. CPU inference and model switching can be slow. Ollama is limited to one concurrent request/loaded model in the override to bound local memory use. GPU configuration is optional and has not been added. Inspect `docker compose -f compose.yaml -f compose.local.yaml logs --tail 50 model-setup ingest backend` if startup fails; do not bypass ingestion or approval to make the UI appear ready.

## 1. Windows local development

Requirements: Python 3.12, Node 24+, Docker Desktop and Ollama. Existing working databases, URLs and volumes should be preserved. No administrative database URL is needed by the API. `SOURCE_DATABASE_URL` is a reader connection; `EXECUTION_DATABASE_URL` can explicitly select a separate reader. Knowledge uses independent ingest/search credentials.

For a **new** installation:

```powershell
python scripts/setup_env.py
```

The helper generates independent random credentials and preserves an existing .env. Do not print the filled-in file or commit it. For an existing installation, preserve the actual URLs/role passwords instead of using new credentials against an old volume.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
docker compose up -d postgres
.\.venv\Scripts\python.exe -m rag.ingest_dense
.\.venv\Scripts\python.exe -m rag.ingest_sparse
.\.venv\Scripts\python.exe -m uvicorn agent.api:app --host 127.0.0.1 --port 8000
```

In a second terminal run `cd frontend`, `npm ci`, `npm run dev`. Vite proxies `/api` to port 8000; the browser needs no separate-origin CORS allowance. If Node is absent from PATH but installed in its standard Windows directory, use `& 'C:\Program Files\nodejs\node.exe'` and add that directory to the terminal's PATH before invoking npm. The application was built with Node 26.15.1 on the host and Node 24 in its container.

For an **existing** working `.env`, keep its URLs and secrets. You can run Python/frontend directly without starting or recreating PostgreSQL. The revised Compose configuration additionally expects POSTGRES_PASSWORD and the three role-password variables. Set them to the existing role credentials before switching that installation to containerized application services. Changing environment variables does not rotate passwords inside an already initialized database.

Initialization scripts run automatically only for a new PostgreSQL data directory. They create missing schemas/tables/roles and insert seeds with ON CONFLICT DO NOTHING; they neither drop data nor rewrite existing seed values. Roles are created only if absent, preserving existing passwords. Existing incompatible table definitions require a reviewed migration; IF NOT EXISTS does not migrate a schema. Do not delete a volume to fix credentials or schema problems. Review/backup existing data and obtain approval before destructive changes.

## Native Linux development and contributor tests

The Docker-only README path is simpler and avoids host model/network configuration. For optional native Linux development, install Python 3.12 with venv support, Node 24+, Docker/Compose, and a local Ollama service. Keep the normal Ollama listener on 127.0.0.1; all native model/database clients below run on the same host. Use a new checkout/database or preserve the existing credentials. This shell procedure is documented but has not been run on a separate native Linux machine:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/setup_env.py
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
docker compose up -d postgres
python -m rag.ingest_dense
python -m rag.ingest_sparse
python -m uvicorn agent.api:app --host 127.0.0.1 --port 8000
```

In another terminal: `cd frontend`, `npm ci`, `npm run dev`. Open the Vite URL (normally http://127.0.0.1:5173) and enter the private app token. Wait for PostgreSQL health before ingestion; inspect `docker compose ps` if it fails. If `ollama pull` cannot connect, start the installed Ollama service first. Initialization is for new volumes and does not migrate an incompatible existing schema.

For actual PostgreSQL/model tests after native setup, from the repository root on Windows:

```powershell
$env:LEDGER_RUN_INTEGRATION = '1'
$env:LEDGER_RUN_OLLAMA = '1'
.\.venv\Scripts\python.exe -m pytest -q
```

On Linux with the venv active:

```bash
LEDGER_RUN_INTEGRATION=1 LEDGER_RUN_OLLAMA=1 python -m pytest -q
```

Omit these opt-in variables for deterministic tests; live cases are skipped, not passed. Run the frontend build/lint in `frontend/` with `npm run build` and `npm run lint`. Tests use temporary conversation memory. Do not point test initialization/cleanup at a database containing private business data.

## 2. Docker Compose application

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose --profile tools run --rm ingest
docker compose ps
```

Open http://127.0.0.1:8080 and enter your configured app token. Backend health is available through `/api/health`; `/api/ready` requires authentication and verifies database/knowledge/model readiness. Health checks are liveness checks, so the backend may be alive before first ingestion completes. Model/database readiness is a separate check.

PostgreSQL is published only on 127.0.0.1:15432 for local tools. The backend is internal to Compose. nginx serves compiled React and proxies `/api` with a CPU-inference-compatible timeout. The runtime backend receives only reader/search credentials; the separate one-shot `ingest` service receives knowledge-write credentials. Application and frontend processes run as unprivileged users. Persistent `postgres_data` and `checkpoint_data` volumes survive ordinary container restarts.

Native Python uses OLLAMA_URL=http://127.0.0.1:11434. Containers use http://host.docker.internal:11434 with an explicit host-gateway mapping. Docker Desktop host connectivity was verified during the isolated stack test. On a different installation, verify host reachability; if the host Ollama bind setting must change, restrict Windows Firewall access to the local Docker/private network. Do not publish Ollama to the public internet. Linux setups may need their host service bound to a Docker-reachable private interface. Pull the configured models on the host first.

The supplied knowledge file is already marked approved. For changes, deliberately archive the previous draft, run `python generate_draft.py`, manually review/approve, then ingest. A newly published version invalidates older pending approvals; resubmit the question. Dense ingestion accepts only approved configuration and caches unchanged embeddings. Sparse publication validates Python BM25 directly; OpenSearch is absent.

Useful commands:

```powershell
docker compose logs backend
docker compose logs postgres
docker compose restart backend
docker compose stop
```

Do not use `down -v` on an installation you need. Backup PostgreSQL with normal pg_dump/restore procedures and back up SQLite files while the single backend is stopped. Encrypt/limit access to backups, which can contain conversation results. Never publish checkpoints.

The isolated host-Ollama verifier builds its own images from the current checkout; it does not depend on images named after the developer's folder:

```powershell
.\.venv\Scripts\python.exe scripts/verify_deployment.py
```

For the optional real-browser check, use Node 24+ and installed Edge/Chrome, then run `python scripts/verify_deployment.py --browser`. Set LEDGER_BROWSER_EXECUTABLE to the browser executable if it is not in a detected standard location. The verifier uses Node's built-in WebSocket/CDP support; no browser automation package or runtime service is added. It tests SQL preview, approval/result rendering, reload/history, preference persistence, new conversations, rejection and preference removal against only the temporary stack. Its own hidden headless browser is closed afterward; its profile and screenshot stay in ignored artifacts for private review. The final audit ran this check successfully.

The verifier uses a random separate Compose project, example-only credentials, separate temporary volumes, no host PostgreSQL port, and a random localhost frontend port. It checks fresh startup, repeat initialization, actual ingestion, authenticated readiness, nginx/API communication, real customer COUNT approval/execution and write rejection, then removes only its own test project/volumes. It does not target the existing installation. Image builds and this complete fresh-stack verification succeeded; see EVALUATION_REPORT.md.

## Troubleshooting and request inspection

Read `/api/ready` using your token without exposing it on screen. A 503 means check PostgreSQL connectivity/roles, a published knowledge version, embedding digest and installed planning model. Existing snapshots preserve the digest; changing the embedding model requires new ingestion. Container liveness alone is not proof of readiness.

Each response includes an X-Request-ID; successful chat responses also include request_id. Correlate that ID in backend JSON logs. Stages include dense_retrieval, sparse_retrieval, reranking, llm, sql_planning, sql_validation, human_approval, pre_execution_validation, sql_execution and workflow outcome. Timings and token counts are actual observations; missing usage is not fabricated. Authenticated `/api/metrics` provides process-local counters, measured totals and actual reported token counts. These reset at restart. No paid tracing service is required or configured.

For a 409, complete/reject the pending approval or wait for the single active workflow. Restore conversation state after a network failure before resending. Use the resume endpoint/button for interrupted non-approval work. An uncertain durable execution claim requires a new question; it is deliberately not replayed. A malformed/ambiguous plan should produce clarification, not an execution bypass. If SQL fails validation twice, narrow the question or inspect the safe failure category and test evidence.

## 3. Proposed AWS production architecture — not deployed

This is an architectural recommendation, not provisioned infrastructure. Do not deploy the local SQLite/one-process demo unchanged behind multiple tasks.

```mermaid
flowchart LR
    User --> R53[Route 53 DNS]
    R53 --> CF[CloudFront HTTPS]
    CF --> S3[Private S3 React assets]
    CF -->|API behavior, no caching| ALB[Application Load Balancer]
    ALB --> ECS[ECS Fargate private backend tasks]
    ECS --> RDS[RDS PostgreSQL and pgvector]
    ECS --> Model[Managed or private capacity-managed inference]
    SM[Secrets Manager] --> ECS
    ECS --> CW[CloudWatch logs and metrics]
```

- Route 53 points the domain at CloudFront. Store compiled frontend assets in a private S3 bucket with CloudFront Origin Access Control, using the regular bucket origin rather than the S3 website endpoint. AWS recommends OAC for this setup. [CloudFront origin access guidance](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html).
- Route authenticated API traffic through an ALB to ECS Fargate backend tasks in private subnets. Disable API response caching, preserve authorization, use HTTPS and restrict ALB/task security groups. Replace the demo token with a reviewed identity-provider integration and shared authorization enforcement. Deploy images through a reviewed registry/build process; no AWS resources or costs have been created here.
- Use an RDS PostgreSQL version with supported pgvector for metadata/vectors, business data where appropriate and PostgreSQL checkpoint/preferences/receipt storage. Keep RDS private, permit connections only from the backend/ingestion security groups, require TLS, backups and tested restores. RDS supports VPC placement and Multi-AZ; verify exact extension/version availability in the chosen region/engine before provisioning. [RDS PostgreSQL documentation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_PostgreSQL.html), [AWS pgvector guidance](https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/choosing-an-aws-vector-database-for-rag-use-cases/choosing-an-aws-vector-database-for-rag-use-cases.pdf).
- Use Secrets Manager with least-privilege IAM/task roles for separate reader/search/ingest credentials. Rotate safely; tasks using injected secrets need a new deployment to obtain updated values. [ECS secret handling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html).
- Send structured logs/metrics to CloudWatch, with retention/access controls and no private query rows/prompts. Add alarms based on measured availability/latency/error rates. Distributed locking, rate limiting and durable request coordination must replace local controls before adding replicas.
- Local CPU Ollama is not a production-ready scalable inference service. Evaluate managed inference or private GPU model serving with capacity, queuing, timeouts, cost and privacy controls. Preserve structured plan validation and benchmark the chosen model. Do not assume Fargate CPU tasks can provide the laptop's model-serving design at enterprise throughput.

Real tenant business data requires schema-specific RLS policies and tests. This proposal does not claim any such isolation or deployed enterprise controls.
