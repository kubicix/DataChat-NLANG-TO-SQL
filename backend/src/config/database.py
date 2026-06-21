"""Async engine + read-only query execution, driven by the active DB adapter."""

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config.settings import settings
from src.core.db.factory import get_adapter
from src.core.exceptions import QueryExecutionError

adapter = get_adapter(settings.DATABASE_URL)
engine = create_async_engine(settings.DATABASE_URL, **adapter.engine_kwargs)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def run_readonly_query(sql: str) -> tuple[list[dict], list[str]]:
    """Run an already-validated SELECT on a read-only connection.

    Returns (rows, columns). Raises QueryExecutionError on a DB-level failure so the
    agent's self-correction loop can feed the message back to the model.
    """
    try:
        async with engine.connect() as conn:
            await adapter.apply_readonly(conn)
            result = await conn.execute(text(sql))
            columns = list(result.keys())
            rows = [dict(row._mapping) for row in result.fetchall()]
            return rows, columns
    except SQLAlchemyError as exc:
        raise QueryExecutionError(str(exc.orig) if exc.__cause__ else str(exc)) from exc
