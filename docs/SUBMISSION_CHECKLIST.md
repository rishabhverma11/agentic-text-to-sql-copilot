# Damco submission checklist

## Technical evidence

- [x] Existing architecture audited before implementation; source baseline preserved in a real new Git repository with developer approval.
- [x] Canonical semantic IDs, missing-rule enrichment, deterministic SQL and AST/security regressions tested.
- [x] Real LangGraph pause/resume, rejection, owner isolation, duplicate decisions and persistent checkpoints tested.
- [x] Reader execution tested against independently written SQL for all five required questions.
- [x] Five-question real Ollama end-to-end run passed after a documented grouping failure/correction.
- [x] Frontend production build and Docker images built; final deployment details are recorded in EVALUATION_REPORT.md.
- [x] RAG golden dataset preserved; fresh results and limitations recorded separately from SQL correctness.
- [x] AI disclosure, AGENTS.md, MCP/configuration inventory, demo script and architecture/security/deployment documents prepared.
- [x] No paid AWS resources created; AWS architecture is a proposal.

## Developer actions before submission

- [ ] Read the changed source and confirm that you can explain each important component.
- [ ] Follow the README on your own machine and rehearse all five queries, approve/reject, restored history and preferences in the browser.
- [ ] Review personal motivation and any human/manual implementation/model-attribution details marked unknown in AI_USAGE.md. General business motivation is used until confirmed.
- [ ] Export genuine ChatGPT and Codex sessions, redact them, and add a truthful export manifest as described in docs/ai-history/README.md. No full exports are currently supplied.
- [ ] Record the 8–10 minute video using docs/DEMO_SCRIPT.md; avoid showing tokens, `.env`, private data or hidden prompts.
- [ ] Review unsupported cases and remaining limitations in the evaluation/security documents. Do not present this demo as a horizontally scalable or tenant-RLS product.
- [ ] Review every staged/tracked file, genuine history export and screenshot. Run `python scripts/secret_scan.py`, pip-audit and npm audit again before publication.
- [ ] Confirm submission rules, final repository destination and public/private visibility. Publishing/pushing requires separate approval; no push has been performed.

Technical checkmarks report executed evidence, not a claim that the manual review, genuine exports, video or publication are complete.
