<div align="center">

<img src="frontend/public/brand/logo_192.png" width="88" alt="DataChat logo" />

# DataChat

**Ask your database questions in plain English. Get safe SQL, a table, a chart and a summary back.**

A local Text-to-SQL analytics chatbot: a LangGraph agent turns natural language into read-only SQL,
runs it, corrects itself on errors and streams every step to a Next.js UI. The LLM runs on your own
machine through Ollama, so no data leaves it.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-agent-1C3C3C)
![Ollama](https://img.shields.io/badge/Ollama-local%20LLM-000000?logo=ollama&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Tests](https://img.shields.io/badge/tests-22%20passed-2ea44f)

</div>

<p align="center">
  <img src="docs/screenshots/demo.gif" width="640" alt="DataChat demo: a question streams the model's reasoning, then returns SQL, a chart, a table and a summary" />
</p>

## Features

- **Local and private.** The model runs on your machine via Ollama. Default model is `gemma4:12b`;
  any Ollama model can be set with `OLLAMA_MODEL`.
- **Agentic self-correction.** If a query fails, the SQL error goes back to the model and it retries,
  up to `AGENT_MAX_CORRECTIONS` times, before giving up gracefully.
- **Two layers of read-only safety.** Every generated query is parsed with `sqlglot` and must be a single
  `SELECT` (CTEs allowed) with an enforced `LIMIT`. The DB connection itself is read-only
  (`PRAGMA query_only=ON`). `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, stacked statements and
  `PRAGMA` are all rejected.
- **Dynamic schema handling.** The schema is reflected live with the SQLAlchemy Inspector and pruned per
  question to keep the prompt small.
- **Live streaming.** A typed WebSocket event stream drives the UI: reasoning (for models that expose a
  thinking channel), generated SQL, results and a token-by-token summary.
- **Auto visualization.** Sortable, paginated tables (TanStack Table) and auto-chosen charts (Recharts).
- **Swappable backends.** `DatabaseAdapter` (SQLite now, MySQL is one subclass away) and `LLMClient`
  (Ollama, plus a deterministic offline stub for tests).

## Screenshots

> Captured from a local run on 2026-12-11 against the Chinook sample DB. The live query screenshots
> used `qwen2.5-coder:7b`; the thinking-log frame comes from the demo recording with `gemma4:12b`.

**Landing page**

<img src="docs/screenshots/01-home.png" width="100%" alt="DataChat landing page" />

**"Top 5 best-selling genres"**: a three-table `JOIN` generated, validated and executed, then charted

<img src="docs/screenshots/02-sql-chart.png" width="100%" alt="Generated SQL and bar chart" />

**Result table and natural-language summary**

<img src="docs/screenshots/03-table-summary.png" width="100%" alt="Result table and summary" />

**Live reasoning stream** (models with a thinking channel)

<img src="docs/screenshots/05-thinking-log.png" width="100%" alt="Thinking log streaming the model's SQL plan" />

**REST API** (FastAPI / OpenAPI)

<img src="docs/screenshots/04-api-docs.png" width="100%" alt="Swagger UI listing the API endpoints" />

## Architecture

```mermaid
flowchart LR
    U(["User"]) --> FE["Next.js UI<br/>useChatSocket"]
    FE <-->|"WS /ws/chat<br/>typed events"| API["FastAPI<br/>main.py"]
    API --> AG["SQL agent<br/>LangGraph"]
    AG --> SM["Schema manager<br/>reflect + prune"]
    AG <-->|"prompt / stream"| LLM["LLMClient<br/>Ollama or stub"]
    AG --> GR{{"Guardrail<br/>sqlglot: SELECT only"}}
    GR --> DB[("DatabaseAdapter<br/>read-only SQLite")]
    SM --> DB
    LLM -.-> OL["Ollama<br/>local model"]
```

The backend follows **Vertical Slice Architecture**: each feature under `backend/src/features/`
(`sql_agent`, `schema_manager`, `chat_history`) owns its router, service and schemas. Shared code lives
only in `core/` (guardrails, DB adapters, LLM clients) and `config/`.

### Agent state machine

Drawn from the graph in [`agent_logic.py`](backend/src/features/sql_agent/agent_logic.py):

```mermaid
stateDiagram-v2
    direction LR
    [*] --> prune
    prune --> generate
    generate --> execute: SQL passes guardrail
    generate --> correct: guardrail violation
    execute --> summarize: rows returned
    execute --> correct: DB error
    correct --> execute: fixed SQL valid
    correct --> correct: still invalid
    correct --> fail: max corrections reached
    summarize --> [*]
    fail --> [*]
```

WebSocket event contract (shared between `events.py` and `frontend/lib/types.ts`):
`thinking · schema_pruned · sql_generated · executing · correcting · result · summary · error · done`

## Quickstart

**Prerequisites:** Python 3.11+ with [uv](https://docs.astral.sh/uv/), Node.js 18+, and
[Ollama](https://ollama.com) with a model pulled (e.g. `ollama pull gemma4:12b`).

```bash
# 1. Sample database (gitignored, download once)
cd backend
curl -L -o chinook.zip https://www.sqlitetutorial.net/wp-content/uploads/2018/03/chinook.zip
unzip chinook.zip && rm chinook.zip      # -> backend/chinook.db

# 2. Backend
cp .env.example .env                     # LLM_PROVIDER=ollama or stub (offline)
uv venv && uv sync --group dev
uv run uvicorn src.main:app --port 8000

# 3. Frontend (new terminal)
cd frontend
npm install && npm run dev               # http://localhost:3000
```

Set `LLM_PROVIDER=stub` to run the whole pipeline without a model.

## Testing

The test suite runs fully offline with the stub LLM against the real Chinook DB.

```bash
cd backend  && uv run pytest && uv run ruff check src tests
cd frontend && npx tsc --noEmit && npm run lint
```

Last run (2026-12-11): **22 passed**, ruff clean, `tsc` clean, ESLint 0 errors.

| Area | What is covered |
| --- | --- |
| Guardrail | `SELECT` gets a `LIMIT`; CTEs pass; `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, stacked queries, `PRAGMA` and garbage are rejected |
| Agent loop | happy path, self-correction recovers, guardrail block gives up, streamed event order |
| Schema | catalog reflection, DDL with foreign keys, small-schema pruning |
| API | `/health`, `POST /chat` end to end, WebSocket event sequence |

## Project docs

- [`STRUCTURE.md`](STRUCTURE.md): file-by-file architecture map and event contract
- [`TECH_STACK.MD`](TECH_STACK.MD): exact stack and versions
- [`RUNNING_GUIDE.md`](RUNNING_GUIDE.md): Windows run guide and troubleshooting
- [`design.md`](design.md): the "Cosmic Aurora" visual system

## Roadmap

- MySQL adapter (`aiomysql`) behind the existing `DatabaseAdapter` interface
- Persistent chat history (currently in memory)

## License

[MIT](LICENSE)
