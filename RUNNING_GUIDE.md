# DataChat — Running Guide

Quick start for running the DataChat Text-to-SQL chatbot locally with Gemma 4 12B on Windows.

## Prerequisites

- **Ollama** installed and running with `gemma4:12b` model
- **Python 3.13+** with `uv` package manager
- **Node.js 18+** with `npm`
- **Database:** SQLite (Chinook sample DB included at `backend/chinook.db`)

## Verify Ollama Setup

```powershell
# Check if gemma4:12b is installed
ollama list
# Should show: gemma4:12b    7.6 GB

# Check if Ollama is running (may show empty if not yet loaded)
ollama ps
```

## Running the Application

### Backend (Python FastAPI)

1. **Navigate to backend directory:**
   ```powershell
   cd "C:\Users\kubicix\Desktop\scorpii\Scorpii Nebula\backend"
   ```

2. **Create virtual environment and install dependencies (first time only):**
   ```powershell
   uv venv
   uv sync --group dev
   ```

3. **Set up environment configuration (first time only):**
   ```powershell
   copy .env.example .env
   ```
   Verify `.env` contains:
   ```
   DATABASE_URL="sqlite+aiosqlite:///./chinook.db"
   LLM_PROVIDER="ollama"
   OLLAMA_MODEL="gemma4:12b"
   OLLAMA_BASE_URL="http://localhost:11434"
   ```

4. **Start the backend server:**
   ```powershell
   uv run uvicorn src.main:app --port 8000
   ```
   Expected output:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000
   ```

### Frontend (Next.js React)

1. **Open a new PowerShell window and navigate to frontend:**
   ```powershell
   cd "C:\Users\kubicix\Desktop\scorpii\Scorpii Nebula\frontend"
   ```

2. **Install dependencies (first time only):**
   ```powershell
   npm install
   ```

3. **Start the frontend dev server:**
   ```powershell
   npm run dev
   ```
   Expected output:
   ```
   ▲ Next.js 16.2.9
   - Local:         http://localhost:3000
   ✓ Ready in 687ms
   ```

## Access the Application

- **Frontend:** Open browser and go to http://localhost:3000
- **Backend API:** http://localhost:8000
- **Backend Health Check:** http://localhost:8000/health
- **WebSocket:** ws://localhost:8000/ws/chat (used by frontend)

## Testing the Setup

1. Open http://localhost:3000 in your browser
2. Ask a question about the database:
   - "What tables do we have?"
   - "Show me all customers"
   - "How many albums are in the database?"
3. Watch Gemma process and generate SQL in real-time

**Note:** First request takes ~5-10 seconds as Gemma loads into Ollama. Subsequent requests are faster.

## Useful Commands

### Backend (from `backend/` directory)

```powershell
# Run tests (offline with stub LLM)
uv run pytest

# Run specific test
uv run pytest tests/test_agent_stub.py::test_happy_path

# Run tests by keyword
uv run pytest -k guardrail

# Lint code
uv run ruff check src tests

# Type checking
npx tsc --noEmit
```

### Frontend (from `frontend/` directory)

```powershell
# Type checking
npx tsc --noEmit

# Linting
npm run lint

# Build for production
npm run build
```

## Environment Variables

### Backend (`.env` file)

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./chinook.db` | Database connection string |
| `LLM_PROVIDER` | `ollama` | `ollama` (Gemma) or `stub` (offline for tests) |
| `OLLAMA_MODEL` | `gemma4:12b` | Model to use with Ollama |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `AGENT_MAX_CORRECTIONS` | `2` | Max self-correction loops |
| `QUERY_ROW_LIMIT` | `500` | Max rows returned per query |
| `QUERY_TIMEOUT_SECONDS` | `15` | Query execution timeout |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend origins |

### Frontend (`.env.local` file)

| Variable | Default | Purpose |
|----------|---------|---------|
| `NEXT_PUBLIC_WS_URL` | `ws://localhost:8000/ws/chat` | Backend WebSocket URL |

## Troubleshooting

### Backend won't start: "Connection refused"
- Verify Ollama is running: `ollama ps`
- If empty, it will load on first request — make a request and wait

### Frontend can't connect to backend
- Check backend is running: `curl http://localhost:8000/health`
- Verify `.env.local` has correct WebSocket URL
- Clear browser cache and refresh

### Tests failing
- Ensure `LLM_PROVIDER=stub` is set (conftest.py handles this)
- Verify `chinook.db` exists in `backend/` directory
- Run: `uv run pytest -v` for detailed output

### Gemma responses are slow
- First request: model is loading from disk (~10s)
- Subsequent requests: <2s typical
- Check system RAM and disk space

### Port already in use
- Backend (8000): `netstat -ano | findstr :8000`
- Frontend (3000): `netstat -ano | findstr :3000`
- Kill process: `taskkill /PID <PID> /F`

## Architecture Overview

- **Backend:** FastAPI + LangGraph state machine + SQLAlchemy + Ollama
- **Frontend:** Next.js + React + TanStack Table + Recharts
- **Database:** SQLite with Chinook sample data
- **LLM:** Ollama running Gemma 4 12B locally
- **Communication:** WebSocket for real-time streaming events

See `STRUCTURE.md` for detailed file-by-file architecture.

## Quick Restart

To shut down and restart both services:

**PowerShell 1 (Backend):**
```powershell
# Press Ctrl+C to stop
cd "C:\Users\kubicix\Desktop\scorpii\Scorpii Nebula\backend"
uv run uvicorn src.main:app --port 8000
```

**PowerShell 2 (Frontend):**
```powershell
# Press Ctrl+C to stop
cd "C:\Users\kubicix\Desktop\scorpii\Scorpii Nebula\frontend"
npm run dev
```

Then refresh http://localhost:3000 in your browser.
