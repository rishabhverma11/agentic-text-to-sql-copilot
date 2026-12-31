# Genuine AI development history

This directory holds genuine selected evidence and export instructions. It does not contain fabricated ChatGPT/Codex conversations.

`2026-12-30-user-request.txt`, when present, is a verbatim copy of the user-supplied task attachment. It is an original user prompt, **not** a session export. AI_USAGE.md, PROJECT_AUDIT.md and the progress log are newly written reports and must not be presented as original conversation transcripts.

`2026-12-31-deployment-request.txt` is the verbatim user attachment for the subsequent final repository/deployment/documentation request. The copied bytes were compared with the attachment using SHA-256. It contains only that visible user prompt, not the assistant's session, hidden instructions, reasoning or tool history. This additional prompt does not fill the missing earlier ChatGPT history.

The final audit found three local session files whose metadata matched this workspace. One was the primary visible conversation; two were internal approval-review sessions and were excluded. A redacted primary-session snapshot and provenance manifest are now in [redacted/](redacted/README.md). Its 31 messages were read by the assistant and checked for known credentials and personal paths. It is an ongoing-session snapshot, not all historical AI development. Earlier ChatGPT sessions remain unavailable here.

The exporter defaults to ignored exports/ for private review and never copies raw logs. Given a genuine local primary-session file, run:

```powershell
python scripts/export_visible_history.py <your-session.jsonl> --output docs/ai-history/exports/new-review
```

It verifies the workspace, rejects internal review sessions, selects only explicit visible user/assistant text, and produces a manifest with the source hash, timestamps, observed model labels and omissions. Three tests verify these privacy boundaries. Automatic redaction is limited: manually review any new selection before including it in the submission. Do not import hidden instructions, private reasoning, account credentials or unrelated sessions.

Before submission, the developer should:

1. Export genuine ChatGPT account conversation data using the account's available export controls, or save the relevant visible conversation transcripts from the original sessions.
2. Review the included Codex snapshot and refresh it after this ongoing session finishes if a complete visible record is required. Use the client export/history controls or the local exporter on the genuine primary session. Include visible prompts/responses and reviewed test outcomes; never include private reasoning or hidden instructions. Disclose all omitted tools/sections.
3. Select architecture, OpenSearch/BM25 migration, semantic/alias debugging, timeout handling, memory/checkpointing and important refactoring conversations that actually exist. Do not invent missing sessions.
4. Keep raw originals in private storage. Put reviewed/redacted copies under `exports/` locally (ignored by Git), then explicitly select safe copies to include in the submission if required. Never force-add unreviewed raw exports.
5. Add a manifest listing original filename, actual session/export date when known, topic, source and every redaction. Replace secrets and unrelated personal/employer information with `[REDACTED: reason]`. Preserve user-visible wording and timestamps otherwise. Disclose any omitted sections.

No earlier ChatGPT model identities, human-code attribution or session times have been fabricated. The Codex model label is an observation from its source log, with its limitation stated in the manifest. If an original session is unavailable, state that plainly in the manifest and submission checklist. The developer's public-release approval remains pending even for the included redacted copy.
