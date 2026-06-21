# DataChat — Backend

Local Text-to-SQL analytics chatbot. NL → SQL → NL over a SQLite (Chinook) database,
FastAPI + Vertical Slice + LangGraph self-correction agent, Gemma 4 12B via Ollama.

## Setup

```bash
cd backend
cp .env.example .env          # adjust if needed
uv venv && uv sync --group dev
```

`chinook.db` must sit in `backend/` (see ../SETUP_REQUIREMENTS.md).

## Run

```bash
uv run uvicorn src.main:app --reload
```

- `GET  /health`            — DB + LLM reachability
- `GET  /schema/tables`     — reflected table list
- `GET  /schema/ddl?table=` — table metadata + DDL
- `POST /chat`              — non-streaming NL→SQL→answer
- `WS   /ws/chat`           — streaming: send `{"question": "..."}`, receive typed
  events (`thinking`, `schema_pruned`, `sql_generated`, `executing`, `correcting`,
  `result`, `summary`, `done`, `error`)
- `POST/GET /sessions...`   — chat history (in-memory)

## LLM provider

- `LLM_PROVIDER=ollama` (default): real Gemma. Backend runs on **Windows** →
  `OLLAMA_BASE_URL=http://localhost:11434`. In WSL, leave it empty to auto-resolve the
  Windows gateway.
- `LLM_PROVIDER=stub`: deterministic offline client. Whole pipeline + tests run with no model.

## Tests

```bash
uv run pytest        # 22 tests, offline (stub LLM, real Chinook DB)
uv run ruff check src tests
```

## Layout (Vertical Slice)

```
src/config/    settings, async engine, Ollama host resolver
src/core/db/   DatabaseAdapter pattern (SQLite now; add MySQLAdapter to extend)
src/core/llm/  LLMClient interface + Ollama + Stub clients
src/core/      read-only SQL guardrail (sqlglot), exceptions
src/features/  schema_manager · sql_agent (LangGraph) · chat_history
```

## Extending to MySQL (future)

1. `uv add aiomysql`
2. Add `core/db/mysql_adapter.py` (dialect_name="mysql", read-only session) and register
   it in `core/db/factory.py`.
3. Set `DATABASE_URL=mysql+aiomysql://...`. Nothing else changes — schema reflection,
   guardrail, and prompts are dialect-driven.
```
