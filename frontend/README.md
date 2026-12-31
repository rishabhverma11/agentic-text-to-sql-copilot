# Agentic Text-to-SQL Copilot frontend

The existing React/Vite design is preserved. App.jsx calls authenticated FastAPI endpoints through the Vite development proxy and nginx in Docker. The token stays in React memory; only a conversation UUID is stored in localStorage.

From this directory run `npm ci`, `npm run dev`, `npm run build` and `npm run lint`. Use Node 24 or newer. See the root README and docs/DEPLOYMENT.md for backend/database/Ollama setup.

The interface includes conversation restore/listing, saved preferences and removal, workflow status, retrieved tables/joins, a safe structured plan, validated SQL copy, approve/reject and real result tables. Pending approval must finish before another question in that thread. A new conversation retains explicitly saved preferences.
