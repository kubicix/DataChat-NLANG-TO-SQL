---
name: datachat-backend
description: Best practices for the DataChat Python backend — FastAPI (async), Vertical Slice, SQLAlchemy 2.0 async, Pydantic v2, sqlglot read-only guardrail, LangGraph agent, Ollama. Use when editing or adding backend code under backend/src.
---

# DataChat Backend — Best Practices

Stack (verified versions in repo): Python 3.11+, FastAPI 0.138, SQLAlchemy 2.0.51 (async),
Pydantic v2 / pydantic-settings, sqlglot 30, LangGraph 1.x, httpx, aiosqlite. Package manager: **uv**.

## Architecture: Vertical Slice

Organize by **feature**, not technical layer. Each slice under `src/features/<feature>/` owns its
`router.py`, `service.py`, `schemas.py` (+ feature-specific files like `agent_logic.py`). Shared code
only in `src/core/` (guardrails, llm, db adapters, exceptions) and `src/config/` (settings, engine).

- Never import one feature from another. Cross-feature reuse → promote to `core/`.
- Give an AI agent only the relevant slice folder as context; that's the point of the structure.

## Async everywhere

- All I/O is `async`. Never call blocking DB/HTTP in a request path.
- SQLAlchemy: `create_async_engine`, `async_sessionmaker`, `async with engine.connect()`.
  For sync-only Inspector reflection, bridge with `await conn.run_sync(fn)` — never open a sync engine.
- HTTP to Ollama: `httpx.AsyncClient` with explicit `httpx.Timeout` (long read for streaming).
- Don't create an `AsyncClient` per token; create once per call inside `async with`.

## Pydantic v2 + settings

- Config is a single `Settings(BaseSettings)` with `SettingsConfigDict(env_file=".env", extra="ignore")`,
  instantiated once as a module singleton (`settings = Settings()`). Read env via this, never `os.environ`
  in feature code.
- Use Pydantic models for all request/response bodies and internal DTOs. v2 idioms: `model_config`,
  `Field(default_factory=...)`, typed `list[X] | None`. Avoid v1 `Config` class / `.dict()` (use `model_dump`).

## SQLAlchemy 2.0 + DB adapter pattern

- DB-specific behavior lives behind `core/db/adapter.py` `DatabaseAdapter` ABC: `dialect_name`,
  `engine_kwargs`, `apply_readonly(conn)`. Pick via `core/db/factory.get_adapter(DATABASE_URL)` from the
  URL scheme. **To add MySQL/Postgres: add one adapter + register it. Touch nothing else.**
- `dialect_name` is the single source of truth fed to both sqlglot and the LLM prompt — keep them in sync.
- Schema introspection uses SQLAlchemy **Inspector** (`inspect(sync_conn)`), not raw INFORMATION_SCHEMA,
  so it stays portable. Cache the reflected catalog; warm it in the lifespan, refresh with `force=True`.

## Security — defense in depth (non-negotiable)

Generated SQL is untrusted. Three independent layers:
1. **Guardrail** (`core/guardrails.py`): parse with `sqlglot.parse(sql, read=dialect)`; reject if not a
   single statement, reject any `Insert/Update/Delete/Drop/Create/Alter/Command/Pragma/Set` node, require a
   `Select`, and enforce/append `LIMIT`. Pure function, exhaustively unit-tested.
2. **Read-only connection**: adapter forces it (`PRAGMA query_only=ON` for SQLite; READ ONLY session for MySQL).
3. **Row limit + statement timeout** from settings.

Never interpolate user/LLM text into SQL by hand — only run guardrail-validated SQL through `run_readonly_query`.
Treat the DB as production even when it's a throwaway test copy.

## LangGraph agent

- State is a `TypedDict(total=False)`. Nodes are `async def node(state) -> dict` returning **partial**
  updates (merged in). Keys not returned are preserved — pass cross-cutting handles (an `emit` callable,
  `max_corrections`) through state once.
- Use `add_conditional_edges(src, router_fn, [".."])` with a sync router returning the next node name.
  Define `START`/entry, `END`. `compile()` once in `__init__`, reuse.
- Self-correction = a loop edge back to a `correct` node that increments an attempt counter; route to a
  terminal `fail` node when `attempt > max`. Bound every loop — never rely on the default recursion limit.
- Expose two entry points: `run()` (`ainvoke`, no-op emit) for HTTP, and `stream()` for WS — run the graph
  as a background task writing events into an `asyncio.Queue`, drain the queue in an async generator.
- For live "thinking" logs, stream the LLM (`client.stream`) inside the node and emit `thinking` vs `content`
  chunks separately. `ainvoke` alone only gives node-level granularity.

## LLM client

- Program against the `LLMClient` ABC (`generate`, `stream` → `StreamChunk{kind, text}`). Pick the concrete
  client in a factory from `settings.LLM_PROVIDER`.
- Always keep a deterministic `StubClient` so the whole pipeline + tests run offline (no Ollama). Tests must
  pass with `LLM_PROVIDER=stub`. Inject a stub with scripted responses to exercise the self-correction loop.
- Ollama: POST `/api/chat`, `stream=True`, `think=True`; read `message.thinking` and `message.content` per
  NDJSON line. Resolve base URL from settings, falling back to the WSL gateway only when unset.

## FastAPI app

- One `lifespan` for startup/shutdown: warm the schema cache, dispose the engine on exit. No module-level I/O.
- Mount each slice's `router`. Register a single exception handler for the `DataChatError` hierarchy
  (each carries its own `status_code`). Add CORS from `settings.cors_origins_list`.
- `/health` reports DB + LLM reachability without failing startup.

## Testing & tooling

- `pytest` + `pytest-asyncio` (`asyncio_mode = "auto"`), `pythonpath = ["."]` so `src` imports work.
- `conftest.py` sets `LLM_PROVIDER=stub` before any src import (Settings is a singleton — env must be set first).
- Test the guardrail's accept/reject matrix, schema reflection against the real `chinook.db`, the full agent
  loop with the stub (happy / self-correction / give-up), and the WS event sequence via `TestClient`.
- Run from `backend/`: `uv run pytest`, `uv run ruff check src tests`. Keep ruff clean.

## Conventions

- Functions ≤ ~40 lines, ≤ 3 nesting levels; extract helpers (see `_produce_sql`, `_run_llm`).
- English everywhere: LLM prompts, summaries, user-facing error messages, code, identifiers, schema.
- Every changed line traces to the task. Don't refactor adjacent working code.
