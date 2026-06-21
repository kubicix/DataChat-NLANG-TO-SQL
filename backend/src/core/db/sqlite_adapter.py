from sqlalchemy.ext.asyncio import AsyncConnection

from src.core.db.adapter import DatabaseAdapter


class SQLiteAdapter(DatabaseAdapter):
    dialect_name = "sqlite"

    async def apply_readonly(self, conn: AsyncConnection) -> None:
        # query_only blocks INSERT/UPDATE/DELETE/DDL for this connection.
        await conn.exec_driver_sql("PRAGMA query_only = ON")
