"""DataChat — FastAPI application bootstrapper."""

from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.config.database import engine
from src.config.ollama_host import resolve_ollama_base_url
from src.config.settings import settings
from src.core.exceptions import DataChatError, datachat_error_handler
from src.features.chat_history.router import router as chat_history_router
from src.features.schema_manager.router import router as schema_router
from src.features.schema_manager.service import schema_manager
from src.features.sql_agent.router import router as agent_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm the schema cache so the first chat doesn't pay reflection cost.
    await schema_manager.load(force=True)
    yield
    await engine.dispose()


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(DataChatError, datachat_error_handler)

app.include_router(schema_router)
app.include_router(agent_router)
app.include_router(chat_history_router)


@app.get("/health")
async def health() -> dict:
    db_ok = await _check_db()
    llm = await _check_llm()
    return {
        "status": "ok" if db_ok else "degraded",
        "project": settings.PROJECT_NAME,
        "database": "ok" if db_ok else "error",
        "tables": len(schema_manager.catalog),
        "llm": llm,
    }


async def _check_db() -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def _check_llm() -> dict:
    info = {"provider": settings.LLM_PROVIDER, "model": settings.OLLAMA_MODEL}
    if settings.LLM_PROVIDER != "ollama":
        info["reachable"] = True
        return info
    base = resolve_ollama_base_url()
    info["base_url"] = base
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{base}/api/tags")
            info["reachable"] = resp.status_code == 200
    except Exception:
        info["reachable"] = False
    return info
