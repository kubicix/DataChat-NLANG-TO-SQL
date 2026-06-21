# DataChat — Local Text-to-SQL Analytics Chatbot

Ask your database questions in plain English. DataChat uses a local LLM
(**Gemma 4 12B** via Ollama) to turn natural language into **safe, read-only SQL**, runs it,
and returns a natural-language summary alongside a sortable table and an auto-chosen chart —
all streamed live, including the model's reasoning.

Built so that non-technical users can pull data analytics safely, without writing SQL.

> **Status:** backend and frontend are both built and working end-to-end. Current database is
> SQLite (the Chinook sample DB); MySQL is the planned production target, supported via a DB
> adapter pattern. See `STRUCTURE.md` for the full architecture and `IMPLEMENTATION_PLAN.md`
> for the original plan.

## Features

- **Local & private:** the model runs on your machine via Ollama (GPU, Q4/Q5 quantization).
- **Agentic self-correction:** if a query errors, the agent feeds the error back to the model
  and retries (LangGraph state machine, up to `AGENT_MAX_CORRECTIONS`).
- **Dynamic schema handling:** the schema is reflected live and pruned per question to keep the
  model's context small.
- **Read-only guardrail:** every generated query is parsed (sqlglot) and must be a single
  read-only SELECT; the DB connection itself is read-only. `DROP/DELETE/UPDATE/ALTER` can never run.
- **Live thinking logs:** the model's reasoning channel streams to the UI as it plans its SQL.
- **Cosmic Aurora UI:** dark, glassmorphic Next.js interface with dynamic tables (TanStack) and
  charts (Recharts). See `design.md`.

## Architecture (at a glance)

- **Backend:** FastAPI + **Vertical Slice Architecture**, async SQLAlchemy 2.0, LangGraph agent,
  Ollama. Slices: `schema_manager`, `sql_agent`, `chat_history`. Swappable LLM client
  (Ollama + an offline deterministic stub) and swappable DB adapter (SQLite now, MySQL later).
- **Frontend:** Next.js App Router, React 19, TypeScript, Tailwind v4. A WebSocket client island
  consumes the agent's typed event stream.

Full map: **`STRUCTURE.md`**. Exact stack: **`TECH_STACK.MD`**.

## Quickstart

Prerequisites: `chinook.db` in `backend/`, Ollama with `gemma4:12b` (Windows host). See
`SETUP_REQUIREMENTS.md`.

```bash
# Backend  (run on Windows for real Gemma; WSL works with the stub)
cd backend
uv venv && uv sync --group dev
uv run uvicorn src.main:app --port 8000        # set LLM_PROVIDER=ollama (real) or stub (offline)

# Frontend
cd frontend
npm install && npm run dev                      # http://localhost:3000
```

## Testing

```bash
cd backend  && uv run pytest && uv run ruff check src tests   # offline (stub + chinook.db)
cd frontend && npx tsc --noEmit && npm run lint
```

The product language is **English** throughout (prompts, summaries, errors, UI).
