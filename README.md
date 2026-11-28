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

Open http://localhost:8000. Stop with `scripts/stop_mac.sh` (the `finally-data`
volume is kept). Options: `--build` rebuilds the image, `--open` opens the browser.
Alternatively: `docker compose up --build`.

Without `MASSIVE_API_KEY` the built-in market simulator is used. Set
`LLM_MOCK=true` for deterministic mock chat responses.

## Backend development

```bash
cd backend
uv run pytest                          # unit tests
uv run uvicorn app.main:app --reload --env-file ../.env   # http://localhost:8000/api/health
```

The SQLite file is created and seeded on first start at `db/finally.db`
(override with `DB_PATH`). The frontend export is served from `backend/static/`
(override with `STATIC_DIR`).

Market data: `backend/market/` holds the simulator and Massive client behind
one interface, a shared price cache, and the feed task. Prices stream at
`GET /api/stream/prices` (SSE). `MASSIVE_POLL_INTERVAL` (seconds, default 15)
sets the Massive polling rate.

Portfolio: `backend/portfolio/` values positions at cache prices, executes market
orders (`execute_trade`, reused by the chat flow) and records value snapshots
every 30s and after each trade. Routes: `GET /api/portfolio`,
`POST /api/portfolio/trade`, `GET /api/portfolio/history`. Only tickers with a
cached price (watchlist or held) can be traded.

Chat: `POST /api/chat {message}` calls LiteLLM -> OpenRouter -> Cerebras
(`openai/gpt-oss-120b`) with structured output, auto-executes the returned
trades and watchlist changes, stores the exchange in `chat_messages`, and
returns `{message, trades, watchlist_changes}`. Each action result has `ok` and
`error`, so failed trades (for example insufficient cash) are reported, not
raised. `LLM_MOCK=true` returns deterministic replies ("buy 5 AAPL",
"add PYPL to watchlist") with no API call. A provider failure returns 502.

Note: the start/stop scripts, frontend and remaining API routes are not implemented yet.
