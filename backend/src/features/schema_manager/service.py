"""Reads the live DB schema via SQLAlchemy Inspector (dialect-agnostic reflection)
and caches a compact DDL catalog for the agent.
"""

from sqlalchemy import inspect
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncEngine

from src.config.database import engine as default_engine
from src.features.schema_manager.schemas import ColumnInfo, ForeignKeyInfo, TableInfo


def _reflect(sync_conn: Connection) -> list[TableInfo]:
    insp = inspect(sync_conn)
    tables: list[TableInfo] = []
    for name in insp.get_table_names():
        if name.startswith("sqlite_"):  # internal bookkeeping tables
            continue
        pk_cols = set(insp.get_pk_constraint(name).get("constrained_columns") or [])
        columns = [
            ColumnInfo(
                name=c["name"],
                type=str(c["type"]),
                nullable=bool(c.get("nullable", True)),
                primary_key=c["name"] in pk_cols,
            )
            for c in insp.get_columns(name)
        ]
        fks = [
            ForeignKeyInfo(
                columns=fk["constrained_columns"],
                ref_table=fk["referred_table"],
                ref_columns=fk["referred_columns"],
            )
            for fk in insp.get_foreign_keys(name)
        ]
        tables.append(TableInfo(name=name, columns=columns, foreign_keys=fks, ddl=_build_ddl(name, columns, fks)))
    return tables


def _build_ddl(name: str, columns: list[ColumnInfo], fks: list[ForeignKeyInfo]) -> str:
    lines = []
    for c in columns:
        parts = [f"  {c.name} {c.type}"]
        if c.primary_key:
            parts.append("PRIMARY KEY")
        if not c.nullable:
            parts.append("NOT NULL")
        lines.append(" ".join(parts))
    for fk in fks:
        lines.append(
            f"  FOREIGN KEY ({', '.join(fk.columns)}) "
            f"REFERENCES {fk.ref_table}({', '.join(fk.ref_columns)})"
        )
    return f"CREATE TABLE {name} (\n" + ",\n".join(lines) + "\n);"


class SchemaManager:
    def __init__(self, engine: AsyncEngine):
        self._engine = engine
        self._catalog: dict[str, TableInfo] = {}

    async def load(self, force: bool = False) -> dict[str, TableInfo]:
        if self._catalog and not force:
            return self._catalog
        async with self._engine.connect() as conn:
            tables = await conn.run_sync(_reflect)
        self._catalog = {t.name: t for t in tables}
        return self._catalog

    @property
    def catalog(self) -> dict[str, TableInfo]:
        return self._catalog

    def ddl_for(self, table_names: list[str]) -> str:
        return "\n\n".join(self._catalog[t].ddl for t in table_names if t in self._catalog)

    def all_ddl(self) -> str:
        return "\n\n".join(t.ddl for t in self._catalog.values())


schema_manager = SchemaManager(default_engine)
