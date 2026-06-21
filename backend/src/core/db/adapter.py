"""Database adapter pattern.

Each adapter isolates everything dialect-specific: the SQLAlchemy dialect name
(used by both sqlglot and the LLM prompt), engine kwargs, and how to enforce a
read-only connection. New backends (MySQL, Postgres) drop in by adding a subclass
and registering it in ``factory.py`` — no changes elsewhere.
"""

from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import AsyncConnection


class DatabaseAdapter(ABC):
    #: SQLAlchemy/sqlglot dialect name, also injected into the LLM prompt.
    dialect_name: str

    @property
    def engine_kwargs(self) -> dict:
        """Extra kwargs passed to ``create_async_engine``."""
        return {}

    @abstractmethod
    async def apply_readonly(self, conn: AsyncConnection) -> None:
        """Make the connection refuse writes before any query runs."""
        ...
