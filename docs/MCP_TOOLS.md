# MCP tools and assistant configuration

No repository MCP server configuration existed in the supplied workspace, and none was added. LedgerAI does not invoke MCP at runtime. PostgreSQL access uses SQLAlchemy drivers and Ollama uses HTTP; these must not be described as MCP integrations.

This development session used host-provided Codex command/file tools and official web-documentation lookup. The host may expose other connected tools, but their availability is not evidence of project usage or repository configuration. No connector tokens, global configuration, private memory or personal settings were copied into the project.

No project `.codex/`, `.agents/`, custom skill, hook, rule extension or AGENTS.md existed at audit time. The newly created root AGENTS.md is the actual project instruction file used for subsequent implementation and verification. It supplies architecture, constraints, commands and testing expectations. No decorative MCP setup or fictitious extension was created.

There is no project `.codex/config.toml`; managed host permissions/configuration govern this session. This absence is deliberate: creating a file during a running session would not establish that the host reloaded it. A future trusted local Codex client may use project overrides, as described in the [official configuration documentation](https://learn.chatgpt.com/docs/config-file/config-basic). Do not copy global credentials or configuration wholesale. Runtime configuration is documented in `.env.example`.

External services actually used for validation were the existing local PostgreSQL and Ollama, Docker Desktop, PyPI vulnerability data via pip-audit, npm advisories, and official LangGraph/OpenAI/AWS documentation. They are not invented MCP servers.
