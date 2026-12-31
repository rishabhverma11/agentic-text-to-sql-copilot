# MCP tools and assistant configuration

No repository MCP server configuration existed in the supplied workspace, and none was added. LedgerAI does not invoke MCP at runtime. PostgreSQL access uses SQLAlchemy drivers and Ollama uses HTTP; these must not be described as MCP integrations.

The public-facing name is now Agentic Text-to-SQL Copilot; historical LedgerAI references and internal environment/database/storage names are retained where appropriate.

This development session used host-provided Codex command/file tools and official web-documentation lookup. The host may expose other connected tools, but their availability is not evidence of project usage or repository configuration. No connector tokens, global configuration, private memory or personal settings were copied into the project.

No project `.codex/`, `.agents/`, custom skill, hook, rule extension or AGENTS.md existed at audit time. The newly created root AGENTS.md is the actual project instruction file used for subsequent implementation and verification. It supplies architecture, constraints, commands and testing expectations. No decorative MCP setup or fictitious extension was created.

There is no project `.codex/config.toml`; managed host permissions/configuration govern this session. This absence is deliberate: creating a file during a running session would not establish that the host reloaded it. A future trusted local Codex client may use project overrides, as described in the [official configuration documentation](https://learn.chatgpt.com/docs/config-file/config-basic). Do not copy global credentials or configuration wholesale. Runtime configuration is documented in `.env.example`.

External services actually used for validation were the existing local PostgreSQL and Ollama, Docker Desktop, PyPI vulnerability data via pip-audit, npm advisories, and official LangGraph/OpenAI/AWS documentation. They are not invented MCP servers.

The recovered primary-session log records an actual read of the host-managed OpenAI Docs SKILL.md. The visible transcript also records that use. It is a generic installed skill used for Codex configuration research, not a custom LedgerAI skill copied into the repository. Historical ChatGPT custom instructions/extensions are not recoverable from this repository; the developer should supply genuine safe evidence if any were used.

Final-audit tools actually executed: pytest, pip-audit, npm audit/build/lint, Docker Compose, the existing PostgreSQL/Ollama clients, a Node built-in CDP browser smoke check and the local visible-history exporter. The browser and export scripts are verification utilities, not MCP servers or new application services. The exporter reads one explicitly selected project session, rejects unrelated/internal review sessions, and omits hidden reasoning/instructions/tool payloads. No global auth/configuration was copied.

On 2026-12-31, reviewer startup preparation added an optional Docker-managed Ollama service, model-setup job and private environment bootstrap. These use the same local HTTP/model integration and Docker tools; they are not MCP servers or new AI providers. Official Ollama Docker and Compose startup-order documentation was consulted. The actual AGENTS.md instructions were updated and used for this work; no fictional project skill/extension/configuration was added.

The subsequent final deployment/documentation request used the same command/file/Docker/test tools plus official AWS, Docker and Caddy web documentation. A local-only gateway verifier checks actual merged configuration and fixture HTTP behavior. The optional Caddy ingress is ordinary HTTP/TLS infrastructure, not MCP or a different LLM provider. No new assistant skill, extension, project config or historical conversation was fabricated. Root AGENTS.md continues to be the actual project instruction file read and followed.
