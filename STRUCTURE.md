# DataChat — Project Structure & Architecture

Full-context map of the codebase for anyone (human or agent) making changes. For terse
agent guidance and commands see `CLAUDE.md`; for the original design record see
`IMPLEMENTATION_PLAN.md`; for the visual system see `design.md`.

## What this is

DataChat is a local **Text-to-SQL analytics chatbot**: the user asks a question in plain
English, a local LLM (Gemma 4 12B via Ollama) turns it into a **safe read-only SQL** query,
the backend executes it, and the UI returns a natural-language summary plus a sortable table
and an auto-chosen chart. Everything streams live over a WebSocket, including the model's
"thinking" channel.

The product language is **English** throughout (prompts, summaries, errors, UI).

## Repository layout

```
Scorpii Nebula/
├── backend/                 # FastAPI service (Python, uv)
├── frontend/                # Next.js app (App Router, TS, Tailwind v4)
├── .claude/skills/          # datachat-backend / datachat-frontend best-practice skills
├── logos/  assets/          # brand assets + UI mockup
├── CLAUDE.md                # terse agent guide + commands
├── STRUCTURE.md             # this file
├── IMPLEMENTATION_PLAN.md   # original plan (now built)
├── SETUP_REQUIREMENTS.md    # environment prerequisites checklist
├── design.md                # Cosmic Aurora visual design system
├── README.MD / TECH_STACK.MD
```

---

## Backend (`backend/`)

FastAPI + **Vertical Slice Architecture**: organized by feature, not by technical layer.
Each slice under `src/features/<feature>/` owns its `router` / `service` / `schemas`. Shared
code lives only in `src/core/` and `src/config/`. Features never import each other.

### Request flow (a chat question)

```
WS /ws/chat ──► SqlAgent.stream() ──► LangGraph state machine ──► typed events ──► WS
                 │
   prune ─► generate ─► [execute | correct] ─► [summarize | correct] ─► END
              │            │          ▲                         │
         guardrail    run query   self-correct (≤ N)        LLM summary
```

### File-by-file

**`src/config/`**
- `settings.py` — single Pydantic `Settings` singleton (env / `.env`). All config flows through it.
- `database.py` — async SQLAlchemy engine built from the active DB adapter; `run_readonly_query()`
  runs a validated SELECT on a read-only connection and returns `(rows, columns)`.
- `ollama_host.py` — resolves the Ollama base URL (settings, else WSL gateway fallback).

**`src/core/db/`** — the DB adapter pattern (extensibility seam)
- `adapter.py` — `DatabaseAdapter` ABC: `dialect_name`, `engine_kwargs`, `apply_readonly(conn)`.
- `sqlite_adapter.py` — SQLite impl; read-only via `PRAGMA query_only=ON`.
- `factory.py` — picks the adapter from the `DATABASE_URL` scheme. **Add MySQL/Postgres here.**

**`src/core/`**
- `guardrails.py` — `validate_and_prepare_sql()`: sqlglot-based read-only validator (single
  SELECT, no DML/DDL, no stacked statements, enforced `LIMIT`). Security layer 1.
- `exceptions.py` — `DataChatError` hierarchy + FastAPI handler.

**`src/core/llm/`**
- `base.py` — `LLMClient` ABC (`generate`, `stream` → `StreamChunk{kind, text}`), `Message` type.
- `ollama_client.py` — streams `/api/chat` with `think=True`; splits `thinking` vs `content`.
- `stub_client.py` — deterministic offline client; intent (SQL vs summary) detected via the
  `"sample data"` marker. Supports scripted SQL responses for self-correction tests.
- `factory.py` — selects client by `LLM_PROVIDER` (`ollama` | `stub`).

**`src/features/schema_manager/`**
- `service.py` — `SchemaManager` reflects the live schema via SQLAlchemy **Inspector**
  (dialect-agnostic), caches a compact DDL catalog (singleton `schema_manager`).
- `pruning.py` — `select_relevant_tables()`: full schema for small DBs (≤ `SMALL_SCHEMA_LIMIT`),
  lexical top-K otherwise.
- `router.py` — `GET /schema/tables`, `GET /schema/ddl?table=`.

**`src/features/sql_agent/`** (the brain)
- `agent_logic.py` — `SqlAgent`: the LangGraph `StateGraph`, nodes (prune/generate/execute/
  correct/summarize/fail), routers, and `run()` (HTTP) / `stream()` (WS, asyncio.Queue).
- `prompt_templates.py` — English system/correction/summary prompts (dialect injected),
  few-shot examples, `extract_sql()`.
- `events.py` — the WS event contract (`event(type, data)`).
- `router.py` — `WS /ws/chat` + `POST /chat`.
- `schemas.py` — `ChatRequest` / `ChatResponse`.

**`src/features/chat_history/`** — in-memory session store + `/sessions...` routes (pluggable).

**`src/main.py`** — app bootstrap: lifespan (warm schema cache, dispose engine), CORS, mounts
routers, exception handler, `GET /health`.

### Security model (defense in depth)
1. `guardrails.py` rejects anything that isn't a single read-only SELECT and caps rows.
2. The DB connection is read-only (`PRAGMA query_only=ON`; READ ONLY session for MySQL).
3. Enforced `LIMIT` + (future) statement timeout. Code treats the DB as production.

---

## Frontend (`frontend/`)

Next.js App Router, React 19, TypeScript (strict), Tailwind v4 (CSS-first). Server Components
by default; the chat is a `'use client'` island. Visual system = **Cosmic Aurora** (`design.md`):
deep night bg, dot grid, drifting aurora wave, glassmorphism, Lucide icons (no emoji).

### Event flow

```
PromptBar ─► useChatSocket.ask() ─► WS send {question}
WS messages ─► reduceTurn() ─► AssistantTurn state ─► AssistantMessage renders:
   ThinkingLog · SQL block · ResultChart · ResultTable · summary
```

### File-by-file

**`app/`**
- `layout.tsx` — fonts (Plus Jakarta Sans / Inter / JetBrains Mono via next/font), metadata, `lang="en"`.
- `globals.css` — Tailwind v4 `@theme` tokens + signature classes (`.glass`, `.dot-grid`,
  `.aurora-text`, `.aurora-wave`, `.gradient-ring`). **Design tokens live here, not a JS config.**
- `page.tsx` — Server Component shell: `AuroraBackground` + `SiteNav` + `ChatExperience`.
- `manifest.ts` — PWA manifest. `favicon.ico` is the app-dir icon.

**`components/`**
- `AuroraBackground.tsx` / `SiteNav.tsx` / `Brand.tsx` — static chrome.
- `chat/ChatExperience.tsx` — the client orchestrator; hero state (empty) vs conversation state.
- `chat/PromptBar.tsx` — floating glass input (Enter to send).
- `chat/ThinkingLog.tsx` — collapsible live reasoning log.
- `chat/AssistantMessage.tsx` — composes one assistant turn (thinking + SQL + chart + table + summary).
- `chat/ResultTable.tsx` — TanStack Table; dynamic columns, sorting, pagination.
- `chat/ResultChart.tsx` — Recharts; auto-picks line (sequential labels) vs bar; `interval={0}`
  + angled X labels keep ticks aligned with bars.

**`lib/`**
- `types.ts` — the `AgentEvent` discriminated union (mirrors `events.py`) + `Turn` types.
- `useChatSocket.ts` — the WebSocket hook: one socket, `ask()`, `reduceTurn()` accumulates events.

### WS event contract (single source of truth = backend `events.py` ⇄ frontend `types.ts`)

`thinking` · `schema_pruned` · `sql_generated` · `executing` · `correcting` · `result` ·
`summary` · `error` · `done`. **Change both sides together.**

---

## Running

Backend (run on **Windows** for real Gemma; WSL is fine with the stub):
```
cd backend
uv venv && uv sync --group dev
uv run uvicorn src.main:app --port 8000        # LLM_PROVIDER=ollama (real) | stub (offline)
```
Frontend:
```
cd frontend
npm install && npm run dev                      # http://localhost:3000
```
`frontend/.env.local` → `NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/chat`.

## Verifying changes
- Backend: `uv run pytest` (offline, stub + real chinook.db) and `uv run ruff check src tests`.
- Frontend: `npx tsc --noEmit` and `npm run lint`.

## Extending to MySQL (the planned path)
Add `aiomysql`, implement `core/db/mysql_adapter.py` (`dialect_name="mysql"`, READ ONLY session),
register it in `core/db/factory.py`, set `DATABASE_URL=mysql+aiomysql://...`. Schema reflection,
guardrail, and prompts are all dialect-driven — nothing else changes.
