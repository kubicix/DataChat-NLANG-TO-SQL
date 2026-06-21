# Full Tech Stack

Versions reflect what is actually installed. Package managers: **uv** (backend), **npm** (frontend).

## Backend (Python & AI orchestration)

- **Language:** Python 3.11+ (dev: WSL 3.12 / Windows 3.13)
- **Framework:** FastAPI (async) + Uvicorn (ASGI, `[standard]` → websockets, uvloop)
- **Inference engine:** Ollama (local model server, REST API)
- **Local LLM:** Gemma 4 12B (`gemma4:12b`, instruction-tuned, native reasoning channel)
- **Agent framework:** LangGraph (`StateGraph` + self-correction loop) on langchain-core
- **Database engine:** SQLAlchemy 2.0 (async)
- **Database driver:** `aiosqlite` (SQLite). MySQL via `aiomysql` is the planned next adapter.
- **Current database:** SQLite — the Chinook sample DB (`backend/chinook.db`, 11 tables)
- **SQL safety:** `sqlglot` (read-only guardrail, dialect-aware parsing)
- **HTTP client:** `httpx` (async, streaming to Ollama)
- **Validation / config:** Pydantic v2 + `pydantic-settings`
- **Testing / lint:** `pytest` + `pytest-asyncio`, `ruff`

DB access and SQL dialect are abstracted behind a **DatabaseAdapter** pattern, and the LLM
behind an **LLMClient** interface (Ollama + an offline deterministic stub).

## Frontend (Next.js analytics UI)

- **Framework:** Next.js 16 (App Router, React Server Components) — React 19, TypeScript (strict)
- **Styling:** Tailwind CSS v4 (CSS-first `@theme`, no `tailwind.config.js`) via `@tailwindcss/postcss`
- **Icons:** `lucide-react` (no emoji, per design system)
- **Animation:** `framer-motion`
- **Data table:** TanStack Table (`@tanstack/react-table`) — dynamic columns, sorting, pagination
- **Charts:** Recharts — line/bar auto-selected from the result shape
- **Realtime:** native WebSocket consuming the backend agent's typed event stream
- **Design system:** Cosmic Aurora (see `design.md`) — fonts Plus Jakarta Sans / Inter / JetBrains Mono

## Tooling / environment

- Ollama runs on the **Windows host** (`127.0.0.1:11434`); run the backend on Windows for the
  real model (WSL can't reach it). WSL is used for development and the offline stub test suite.
- See `STRUCTURE.md` for architecture and `SETUP_REQUIREMENTS.md` for environment setup.
