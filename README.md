# FinAlly

AI-powered trading workstation: live streaming market data, a simulated
portfolio, and an LLM chat assistant that can analyze positions and execute
trades. Single container, single port (8000): FastAPI backend serving a
Next.js static export, SQLite for persistence.

Full specification: [planning/PLAN.md](planning/PLAN.md).

## Layout

- `frontend/` - Next.js TypeScript project (static export)
- `backend/` - FastAPI `uv` project
- `planning/` - project documentation shared by agents
- `scripts/` - Docker start/stop scripts
- `test/` - Playwright E2E tests
- `db/` - runtime volume mount for the SQLite file

## Run

```bash
cp .env.example .env     # set OPENROUTER_API_KEY
scripts/start_mac.sh     # or scripts/start_windows.ps1
```

Open http://localhost:8000. Stop with `scripts/stop_mac.sh`.

Without `MASSIVE_API_KEY` the built-in market simulator is used. Set
`LLM_MOCK=true` for deterministic mock chat responses.

Note: the start/stop scripts and application code are not implemented yet.
