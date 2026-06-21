# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

DataChat — a local Text-to-SQL analytics chatbot. Natural language → safe read-only SQL → executed →
natural-language summary + structured data for tables/charts. **Both backend (`backend/`) and frontend
(`frontend/`) are built and working end-to-end.** Current DB is SQLite (Chinook); MySQL is the planned
target via a DB adapter pattern.

Docs: **`STRUCTURE.md`** is the full architecture map (backend + frontend, file-by-file, event contract) —
read it for context. `IMPLEMENTATION_PLAN.md` is the original plan, `SETUP_REQUIREMENTS.md` the env checklist,
`design.md` the visual system.

There are two project skills — **invoke them before editing**:
- `datachat-backend` for anything under `backend/src`.
- `datachat-frontend` for anything under `frontend/`.

## Commands

All backend commands run from `backend/`. Package manager is **uv**.

```bash
# setup
cd backend && uv venv && uv sync --group dev

# run the API (App is src.main:app)
uv run uvicorn src.main:app --reload

# tests (offline: stub LLM + real chinook.db) — must stay green
uv run pytest
uv run pytest tests/test_agent_stub.py            # single file
uv run pytest tests/test_agent_stub.py::test_happy_path   # single test
uv run pytest -k guardrail                          # by keyword

# lint (keep clean)
uv run ruff check src tests
```

In WSL, the dev venv is kept off the Windows mount — prefix commands with
`export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/datachat"`.

Frontend commands run from `frontend/` (npm):

```bash
npm install
npm run dev            # http://localhost:3000  (expects backend WS on :8000)
npx tsc --noEmit       # typecheck (strict) — keep clean
npm run lint
```

## Critical environment facts

- **Database:** SQLite + the Chinook sample DB at `backend/chinook.db` (11 tables). It must be present;
  tests reflect against it. MySQL is the eventual prod target, deferred (see adapter pattern below).
- **LLM:** Ollama model `gemma4:12b` runs on the **Windows host** bound to `127.0.0.1`. From WSL the port is
  unreachable, so **run the backend on Windows** for real Gemma (`OLLAMA_BASE_URL=http://localhost:11434`).
- `LLM_PROVIDER=stub` (default in tests) runs the entire pipeline offline with a deterministic client — no
  Ollama needed. Flip to `LLM_PROVIDER=ollama` for the real model. Tests must pass with the stub.
- The product language is **English** throughout: LLM prompts, summaries, error messages, and all frontend UI copy. Code, identifiers, and the DB schema are English too.

## Architecture (big picture)

FastAPI + **Vertical Slice Architecture**: code is organized by feature, not technical layer. Each slice under
`src/features/<feature>/` owns its `router.py` / `service.py` / `schemas.py`. Shared code only lives in
`src/core/` and `src/config/`. Features never import each other; promote shared logic to `core/`.

The request flow for a chat question (the heart of the system):

1. **`features/sql_agent/agent_logic.py`** — a **LangGraph** `StateGraph` state machine drives everything:
   `prune → generate → [execute | correct] → [summarize | correct] → END`, with a **self-correction loop**
   (capped at `AGENT_MAX_CORRECTIONS`) that feeds SQL execution errors back to the model. It exposes `run()`
   (HTTP, non-streaming) and `stream()` (WebSocket, drains an `asyncio.Queue` of typed events).
2. **`features/schema_manager/`** — reflects the live DB schema via SQLAlchemy **Inspector** (dialect-agnostic),
   caches a compact DDL catalog, and `pruning.py` selects relevant tables (sends the full schema for small DBs).
3. **`core/guardrails.py`** — every model-generated query passes a `sqlglot` read-only validator: single
   statement, SELECT only, no DML/DDL, enforced `LIMIT`. This is layer 1 of security.
4. **`core/db/` adapter pattern** — `DatabaseAdapter` ABC isolates everything dialect-specific (`dialect_name`,
   engine kwargs, `apply_readonly`). `factory.get_adapter()` picks it from the `DATABASE_URL` scheme. The
   read-only connection (`PRAGMA query_only=ON` for SQLite) is security layer 2. **To support MySQL: add one
   adapter subclass + register it; nothing else changes.** `dialect_name` is the single source of truth fed to
   both sqlglot and the LLM prompt.
5. **`core/llm/`** — `LLMClient` ABC with `OllamaClient` (streams thinking + content from `/api/chat`) and
   `StubClient` (deterministic, offline). `factory.get_llm_client()` selects by `LLM_PROVIDER`.

`main.py` wires slices together, warms the schema cache in the `lifespan`, and exposes `/health`,
`POST /chat`, `WS /ws/chat`, `/schema/*`, and `/sessions/*` (in-memory chat history).

**Frontend:** Next.js App Router, Server Components by default; the chat is a `'use client'` island.
`lib/useChatSocket.ts` holds the WebSocket and reduces events into turn state; `components/chat/*`
render the thinking log, SQL, TanStack table, and Recharts chart. The visual system is **Cosmic Aurora**
(`design.md`) — tokens in `app/globals.css` via Tailwind v4 `@theme`.

**WS event contract is shared:** backend `features/sql_agent/events.py` ⇄ frontend `lib/types.ts`
(`thinking · schema_pruned · sql_generated · executing · correcting · result · summary · error · done`).
Change both sides together.

## Conventions

- Async everywhere; never block a request path. Bridge sync-only APIs (Inspector) with `conn.run_sync(...)`.
- Pydantic v2 + a single `Settings` singleton (`src/config/settings.py`); read config through it, not `os.environ`.
- Tests set `LLM_PROVIDER=stub` in `conftest.py` before any src import (Settings is a singleton). Cover the
  guardrail accept/reject matrix, schema reflection, the full agent loop (happy / self-correction / give-up),
  and the WS event sequence.
