# Design decisions

| Decision | Reason and tradeoff |
|---|---|
| Preserve the existing stack | Keeps the project explainable and retains the existing offline and online workflow. |
| Hybrid dense + BM25 | Embeddings recognize paraphrases; BM25 preserves exact schema/business tokens. Neither alone guarantees retrieval completeness. |
| HNSW in pgvector | Approximate nearest-neighbor indexing stays in PostgreSQL with useful speed/recall tradeoffs. Memory/index tuning and filtered recall need measurement on larger corpora. |
| Python BM25 | The supplied repository already used it online after OpenSearch connectivity problems; this session completed offline migration and removed the service. Cached token corpora/scores scale with documents/tokens; the 10,000-chunk and eight-version limits bound this local implementation. |
| RRF | Combines rank order without calibrating incomparable cosine/BM25 scores; k=60 is inherited, not an optimized benchmark claim. |
| Optional LLM reranking | May improve ordering, but adds CPU latency. Disabled by default in the sample environment; malformed responses/timeouts preserve RRF. No measured benefit is claimed from a disabled run. |
| Approved semantic layer | The model must select approved definitions and exact filter values, rather than invent business calculations. Canonical IDs resolve the distinction between document IDs and rule IDs. |
| Bounded targeted enrichment | A glossary in top-K may lack its semantic rule. Fetch only referenced IDs/retrieved tables in the exact published scope, with hard upper bounds. |
| BFS FK paths | Simple, deterministic, inspectable path discovery over authorized real relationships. A join tree avoids adding every edge between selected tables. Ambiguous parallel FKs and aggregate fanout fail closed. |
| Structured LLM plan, deterministic compilation | Qwen interprets business intent; Python compiles complete supported semantics. This removes an unnecessary second model call and avoids alias-formatting mistakes. SQLGlot remains independent. |
| Explicit dimension verification | Real inference omitted requested city grouping. Match literal dimension names against the physical catalog and clarify ambiguous columns; do not hardcode city or metric IDs. Synonyms beyond the model/catalog still need improvement. |
| LangGraph StateGraph | Explicit states, conditional edges, persistent checkpoints and interrupt/resume fit predictable orchestration. Multiple autonomous agents add no demonstrated value here. |
| Human approval | Users inspect SQL/business semantics before execution. Approval is bound to immutable request state and followed by fresh checks. It is an additional boundary, not a replacement for validation. |
| SQLite locally | Simple durable local checkpoints/preferences/receipts with one worker. Move them to PostgreSQL with distributed coordination before multiple replicas. |
| Read-only role + read-only transaction | Database permissions and transaction mode independently restrict writes; AST checks further restrict read behavior and plan agreement. |
| Deterministic result answers | Simple scalar formatting uses actual values and preserves Decimal precision. No model is needed to restate a number. |
| Local Ollama | Avoids paid APIs and keeps inference on the laptop. CPU latency, queuing and availability limit throughput; use a capacity-managed inference service in production. |
| Optional single-VM HTTPS gateway | Keeps the same app/database/models for an invited remote demo; Caddy supplies TLS and a peer-IP allowlist. It is not a scalable identity or production architecture. Local Docker remains primary and cloud deployment remains unperformed. |

Enterprise changes would include identity-provider integration, real business-data RLS, shared persistence/coordination, corpus/search scaling based on measured workloads, robust deployment/backup operations and a larger semantic evaluation set. No extra infrastructure is implemented just for a diagram.
