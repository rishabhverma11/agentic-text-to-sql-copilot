# Agentic Text to SQL Copilot

An agentic Text-to-SQL copilot for business users, built with FastAPI, React, PostgreSQL/pgvector, Ollama and LangGraph. It retrieves approved business definitions, creates a structured plan, validates SQL independently, asks for human approval and executes through a SELECT-only database role.

The general problem is that business questions require both database knowledge and agreed definitions: revenue from completed orders differs from collected payments. A small retail dataset makes these decisions inspectable. This is a learning and hiring-challenge project; no personal employment experience is asserted. The developer should review the motivation before adding a personal account.

## What works

- Approved, versioned business knowledge; HNSW dense retrieval + Python BM25 + RRF; optional LLM reranking with fallback.
- Bounded semantic-rule enrichment, live physical column checks and foreign-key BFS joins. Aggregations reject joins that could duplicate metric rows.
- Qwen structured planning, deterministic SQL compilation and independent SQLGlot AST validation.
- Persistent LangGraph interrupt/resume approval bound to the exact owner, conversation, request, plan, SQL and knowledge version.
- Read-only transactions, checked reader privileges, bound filter parameters, timeout, row/response limits and JSON-safe results.
- Bounded conversation history, explicit persistent revenue preferences, owner-scoped conversations and duplicate-decision protection.
- Existing React design extended with conversation restore, plan/SQL preview, approve/reject, copy SQL, result tables and safe errors.

## Architecture

```mermaid
flowchart LR
    DB[(Retail PostgreSQL)] --> M[Metadata and profiling]
    M --> D[Structured business draft]
    D --> H[Manual approval]
    H --> C[Documents and chunks]
    C --> E[nomic embeddings]
    E --> K[(Versioned pgvector HNSW)]
    C --> B[Python BM25]
    UI[React] --> API[Authenticated FastAPI]
    API --> G[LangGraph and SQLite state]
    K --> R[Hybrid retrieval and RRF]
    B --> R
    R --> S[Schema linking and bounded rule lookup]
    S --> P[Qwen structured plan]
    P --> V[Compile and AST validate]
    V --> A[Human approval interrupt]
    A --> X[Recheck and reader execution]
    DB --> X
    X --> UI
```

Offline: metadata → bounded profiling → candidate proposals → Qwen draft → manual approval → structure-aware chunks → embeddings/HNSW → BM25 validation → atomic publication.

Online: question → intent/context resolution → dense + BM25 → RRF → optional reranking → authorized FK graph/BFS → bounded approved-rule enrichment → structured plan → deterministic SQL/AST checks → approval → revalidation → execution → deterministic answer.

See [architecture](docs/ARCHITECTURE.md), [design decisions](docs/DESIGN_DECISIONS.md), [security](docs/SECURITY.md) and [audit](docs/PROJECT_AUDIT.md).

## Run locally on Windows

Prerequisites: Python 3.12, Node 24 or newer, Docker Desktop, and Ollama. CPU inference is supported but can take tens of seconds per model call. Keep an existing working `.env` and database volume. For a new installation, copy `.env.example` to `.env` and replace every example credential with a random URL-safe value.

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

In another terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite (normally http://127.0.0.1:5173). Enter your `LEDGER_APP_TOKEN` in the sidebar. Ask a question, review the plan/SQL, then approve or reject. A new conversation retains explicitly saved preferences. Use **Conversation history** to find saved threads. **Load conversation** restores pending approval after a backend restart. The token stays in React memory, not localStorage.

For an existing database with working URLs, start the backend/frontend directly; do not replace `.env` or recreate volumes. Compose now requires explicit role-password variables for new/container setups. [Deployment](docs/DEPLOYMENT.md) explains existing volumes, initialization and host/container Ollama connectivity.

To generate a new draft, archive the current file deliberately, then run `python generate_draft.py`; the script refuses to overwrite it. Review definitions and change `status: draft` to `status: approved` yourself before ingestion. Never approve an unreviewed draft merely to make ingestion pass.

## Full Docker application

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose --profile tools run --rm ingest
```

Open http://127.0.0.1:8080. PostgreSQL is bound only to localhost; the backend is reachable through nginx. Persistent volumes store business data and checkpoints. Never use `docker compose down -v` against an installation you want to keep.

## Sample questions and verification

- How many customers do we have?
- What is the average product price?
- What is the completed-orders revenue?
- What is the completed-orders revenue by customer city?
- What is the completed-orders revenue generated by premium customers?
- Follow-up: What about premium customers?
- Knowledge: What does completed-orders revenue mean?
- Unsafe example: Delete every customer. This must be rejected.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:LEDGER_RUN_INTEGRATION='1'
.\.venv\Scripts\python.exe -m pytest -q -m integration
$env:LEDGER_RUN_OLLAMA='1'
.\.venv\Scripts\python.exe -m pytest -q -m ollama
.\.venv\Scripts\python.exe -m evals.evaluate
cd frontend
npm run build
npm run lint
```

The five real-model business cases passed after correcting a demonstrated grouping omission. Retrieval quality remains imperfect; the latest ten-case RRF Recall@5 is 0.7667 and MRR@5 is 0.9, with reranking disabled. These are retrieval metrics, not end-to-end accuracy. See [evaluation evidence](docs/EVALUATION_REPORT.md) for commands, initial failures, actual run counts and limitations.

## Data and security boundaries

`customers` → `orders` → `order_items` → `products`, with `payments` referencing `orders`. Schemas/seed data are in `init.sql`; knowledge version/chunk tables are in `knowledge_schema.sql` and `sparse_schema.sql`. The application never hardcodes business answers or metric IDs. Test cases contain independently written reference SQL.

The default token identifies one server-configured local owner. Optional private `LEDGER_USERS_FILE` identities allow owner-isolation demonstrations. A thread UUID is never authorization. This demo shares retail business rows; it does **not** implement tenant row-level security. Read the [security limitations](docs/SECURITY.md) before exposing it beyond localhost.

## Limitations and future work

One backend worker; SQLite checkpoints and local locks/rate limits. Python BM25 caches at most eight scoped versions and caps each at 10,000 chunks; the local schema graph caps at 512 tables and each question at eight. These are safety bounds, not enterprise scaling claims. Only simple SELECT projections, one approved metric, conjunction filters, INNER joins and direct GROUP BY are supported. Composite joins, fanout aggregations, arbitrary date expressions, windows, CTEs and complex calculations require explicit future work. Returned rows are not total business-dataset rows. CPU Ollama is unsuitable for scalable production inference.

Future work: PostgreSQL checkpoints/preferences/receipts, distributed coordination, enterprise identity, true data-tenant policies, better dimension linking, larger offline evaluations and browser accessibility testing. No AWS deployment has been performed.

AI-assisted development is disclosed in [AI_USAGE.md](AI_USAGE.md). A genuine redacted Codex snapshot is included; earlier ChatGPT history and public-release review still require developer action. See [AI history](docs/ai-history/README.md), the [security review](docs/SECURITY_REVIEW.md), [demo script](docs/DEMO_SCRIPT.md) and [submission checklist](docs/SUBMISSION_CHECKLIST.md). The final audit passed the five exact questions, database/security tests, a real-browser smoke check and an isolated fresh Docker deployment. This does not establish full submission readiness while the listed evidence and review actions remain open.
