# Plan: DataChat — Local Text-to-SQL Analytics Chatbot (Backend-first)

> **Status (historical record):** This was the original plan. Phases 1–7 are **built and working**:
> the FastAPI backend (all slices, LangGraph agent, guardrail, adapters) and the Next.js frontend
> (Cosmic Aurora UI, WebSocket chat, table + chart). One change from the plan below: the product
> language is now **English** (not Turkish). For the current architecture see `STRUCTURE.md`.

## Context

Greenfield repo. Goal: a local NL→SQL→NL chatbot. User asks in natural language,
system generates **safe read-only SQL**, executes it, then returns both a
natural-language summary and structured data for tables/charts. Architecture fixed by
README: **FastAPI + Vertical Slice**, async SQLAlchemy 2.0, LangGraph self-correction
agent, Gemma 4 12B via Ollama, Next.js frontend.

Decisions locked with user:
- **Project name:** **DataChat** (package `datachat`).
- **Scope:** backend full first; Next.js **skeleton** as a later phase (Phase 7).
- **Transport:** WebSocket (thinking-mode logs + token streaming + agent state events).
- **Database:** **SQLite (Chinook test DB) for now**, but behind a **DB adapter pattern**
  so MySQL/Postgres drop in later by adding one adapter — no rewrite. Chinook = 11 related
  tables (customers, invoices, employees, albums, tracks…), great for multi-JOIN / GROUP BY testing.
- **Schema introspection:** SQLAlchemy **Inspector (reflection)** — dialect-agnostic, not raw
  `INFORMATION_SCHEMA`.
- **LLM:** Ollama on **Windows host**, model **`gemma4:12b`** already pulled + tested + loaded.
  Backend in WSL reaches it via `OLLAMA_HOST=0.0.0.0` (Windows) + WSL gateway IP (or run backend on Windows).
- **LLM client swappable:** `OllamaClient` (primary) + `StubClient` (deterministic, offline tests/CI).
  Pipeline + tests run end-to-end **without** Ollama.

Outcome: a runnable, tested backend where the full agent loop works against Chinook (SQLite)
with the stub LLM today, flips to real Gemma with one env var, and can target MySQL later by
adding a `MySQLAdapter`.

---

## Tech & conventions

- Python 3.11+, `pyproject.toml`, deps via `uv` (fallback `pip`).
- Async everywhere (FastAPI, SQLAlchemy async, httpx, aiosqlite).
- Pydantic v2 + `pydantic-settings` for config.
- Tests: `pytest` + `pytest-asyncio`. Lint: `ruff`.
- Vertical Slice: each feature owns `router/service/schemas`; shared only in `core/` + `config/`.

## Directory layout (target)

```text
backend/
├── pyproject.toml
├── .env.example
├── chinook.db                       # SQLite test DB (downloaded, see SETUP_REQUIREMENTS.md)
├── src/
│   ├── main.py                      # FastAPI bootstrap, lifespan, CORS, router mounting
│   ├── config/
│   │   ├── settings.py              # pydantic-settings; DATABASE_URL + Ollama + app config
│   │   ├── database.py              # async engine via active adapter, get_session, run_readonly_query
│   │   └── ollama_host.py           # resolve Windows host IP from /etc/resolv.conf (WSL)
│   ├── core/
│   │   ├── db/                       # DB ADAPTER PATTERN (extensibility)
│   │   │   ├── adapter.py           # DatabaseAdapter ABC: engine_url, apply_readonly(),
│   │   │   │                        #   dialect_name (for prompt+sqlglot), introspection hooks
│   │   │   ├── sqlite_adapter.py    # SQLiteAdapter: PRAGMA query_only=ON / mode=ro, dialect="sqlite"
│   │   │   └── factory.py           # pick adapter from DATABASE_URL scheme  (mysql/pg → add later)
│   │   ├── guardrails.py            # sqlglot read-only validator (dialect from adapter)
│   │   ├── exceptions.py            # domain exceptions + FastAPI handlers
│   │   └── llm/
│   │       ├── base.py              # LLMClient interface (generate, stream, thinking parse)
│   │       ├── ollama_client.py     # httpx async → /api/chat, parse Gemma thinking channel
│   │       ├── stub_client.py       # deterministic fake SQL + summary for tests/offline
│   │       └── factory.py           # build client from settings.LLM_PROVIDER
│   └── features/
│       ├── schema_manager/
│       │   ├── router.py            # GET /schema/tables, GET /schema/ddl
│       │   ├── service.py           # SQLAlchemy Inspector reflection → DDL+index metadata, cache
│       │   ├── pruning.py           # dynamic schema pruning (keyword/fuzzy table selection)
│       │   └── schemas.py
│       ├── sql_agent/
│       │   ├── router.py            # WS /ws/chat  (+ HTTP /chat fallback, non-stream)
│       │   ├── agent_logic.py       # LangGraph state machine + self-correction loop
│       │   ├── prompt_templates.py  # system prompt + few-shot; DIALECT injected dynamically
│       │   ├── events.py            # WS event schema (thinking/sql/exec/result/error/done)
│       │   └── schemas.py
│       └── chat_history/
│           ├── router.py            # GET/POST sessions + messages
│           ├── service.py           # in-memory session store (Phase 1), pluggable
│           └── schemas.py
└── tests/
    ├── conftest.py
    ├── test_guardrails.py
    ├── test_schema_manager.py       # reflection against chinook.db
    ├── test_agent_stub.py           # end-to-end agent loop with StubClient on Chinook
    └── test_ws_chat.py
frontend/                            # Phase 7 (skeleton only)
```

---

## Build phases

### Phase 1 — Scaffold & config
- `pyproject.toml` deps: `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `aiosqlite`,
  `pydantic`, `pydantic-settings`, `httpx`, `sqlglot`, `langgraph`, `langchain-core`,
  `websockets`; dev: `pytest`, `pytest-asyncio`, `ruff`, `asgi-lifespan`.
  (MySQL later: add `aiomysql` + `MySQLAdapter`.)
- `config/settings.py`: `DATABASE_URL` (default `sqlite+aiosqlite:///./chinook.db`),
  `LLM_PROVIDER` (`ollama|stub`), `OLLAMA_BASE_URL`, `OLLAMA_MODEL=gemma4:12b`,
  `AGENT_MAX_CORRECTIONS=2`, `QUERY_ROW_LIMIT`, `CORS_ORIGINS`, `PROJECT_NAME=DataChat`.
- `config/ollama_host.py`: if `OLLAMA_BASE_URL` unset, derive WSL gateway from `/etc/resolv.conf`.
- `.env.example` documents all vars.

### Phase 2 — DB adapter pattern + engine (`core/db/`, `config/database.py`)
- `core/db/adapter.py`: `DatabaseAdapter` ABC —
  `dialect_name` (sqlite/mysql, used by sqlglot + prompt), `engine_kwargs`,
  `async apply_readonly(conn)`, `default_limit_clause`. Keeps every dialect-specific
  decision in one place.
- `core/db/sqlite_adapter.py`: enforces read-only via `PRAGMA query_only=ON` per connection
  (and/or `mode=ro` URI). `dialect_name="sqlite"`.
- `core/db/factory.py`: choose adapter from `DATABASE_URL` scheme → today only SQLite;
  MySQL/Postgres = add a class + register.
- `config/database.py`: `create_async_engine(DATABASE_URL, **adapter.engine_kwargs)`,
  `async_sessionmaker`, `get_db` dependency, `run_readonly_query(sql) -> rows, columns`
  (applies adapter read-only + statement timeout + hard `LIMIT` if absent).

### Phase 3 — Core: guardrails + exceptions + LLM clients
- `core/guardrails.py`: parse with `sqlglot` (dialect from adapter); **reject** if not a single
  `SELECT` (block `DROP/DELETE/UPDATE/ALTER/INSERT/PRAGMA write/ATTACH/multiple statements`).
  Enforce/append `LIMIT`. Pure function, fully unit-tested.
- `core/llm/base.py`: `LLMClient` ABC — `async generate(messages)`, `async stream(messages)`
  yielding chunks that separate `thinking` vs `content`.
- `core/llm/ollama_client.py`: httpx streaming `POST /api/chat`, parse Gemma reasoning channel.
- `core/llm/stub_client.py`: deterministic canned valid `SELECT` over Chinook + fake thinking trace.
- `core/llm/factory.py`: pick by `settings.LLM_PROVIDER`.

### Phase 4 — schema_manager slice
- `service.py`: reflect schema via SQLAlchemy **Inspector** (`engine.connect()` + `run_sync(inspect)`)
  → per-table {columns, types, PK/FK, indexes} + compact DDL string. In-memory cache, warmed on startup.
- `pruning.py`: dynamic schema pruning — score tables by keyword/fuzzy overlap on the question,
  return top-K DDL only (small context). Lexical first; embeddings swappable later.
- `router.py`: `GET /schema/tables`, `GET /schema/ddl?table=`.

### Phase 5 — sql_agent slice (the brain)
- `agent_logic.py`: **LangGraph** state machine. State = {question, pruned_schema, sql,
  attempt, error, rows, columns, summary}. Nodes:
  `prune_schema → generate_sql → guardrail_check → execute → (error?) correct_sql ↺ → summarize`.
  Self-correction capped at `AGENT_MAX_CORRECTIONS=2`; SQL error fed back to model.
- `prompt_templates.py`: system prompt with **dialect injected** (`adapter.dialect_name`),
  read-only rules, few-shot (Chinook examples), correction template.
- `events.py` + `router.py`: **WS `/ws/chat`** streams typed events: `thinking`,
  `sql_generated`, `executing`, `correcting`, `row_chunk`/`result`, `summary`, `error`, `done`.
  HTTP `POST /chat` non-streaming fallback.

### Phase 6 — chat_history slice + main wiring
- `service.py`: in-memory session/message store behind an interface.
- `main.py`: FastAPI app, lifespan (engine + adapter, warm schema cache, build LLM client,
  resolve Ollama host), CORS for Next.js, mount routers, exception handlers,
  `GET /health` (DB + LLM reachability).

### Phase 7 — Frontend skeleton (later, lighter)
- Next.js App Router + Tailwind v4 + shadcn/ui. Chat page, `useChatSocket` hook consuming WS
  events (thinking log + streamed summary), **placeholder** TanStack Table + Recharts from `result`.

---

## Files most likely to need iteration
- `core/guardrails.py` (security-critical — most tests)
- `core/db/adapter.py` + `sqlite_adapter.py` (extensibility seam)
- `features/sql_agent/agent_logic.py` (LangGraph loop)
- `features/sql_agent/prompt_templates.py` (Gemma + dialect tuning)

## Security notes
- Defense in depth: (1) `sqlglot` guardrail rejects non-SELECT, (2) adapter read-only
  (`PRAGMA query_only=ON` for SQLite), (3) enforced `LIMIT` + statement timeout.
  Code treats DB as production even though Chinook is a throwaway test DB.

---

## Verification

1. **Unit/integration (no Ollama):** `pytest` green — guardrail accept/reject, schema
   reflection against `chinook.db`, `test_agent_stub` runs full LangGraph loop with `StubClient`
   on Chinook, `test_ws_chat` asserts WS event sequence.
2. **Real Gemma:** confirm `curl http://<gateway>:11434/api/tags` from WSL lists `gemma4:12b`;
   set `LLM_PROVIDER=ollama`, `uvicorn src.main:app`. Manual WS chat over Chinook → live thinking
   stream + correct SQL + NL summary; force a bad query to verify self-correction.
3. **Extensibility check:** confirm swapping `DATABASE_URL` to another SQLite file works with
   zero code change; MySQL = future `MySQLAdapter`.

## Open prerequisites from user
- Download `chinook.db` into `backend/` (link in SETUP_REQUIREMENTS.md).
- Ollama: DONE (gemma4:12b pulled + tested). Just confirm WSL→Windows reachability if backend runs in WSL.
- Optional: 3–5 example questions + answer language (TR/EN) for few-shot tuning.
