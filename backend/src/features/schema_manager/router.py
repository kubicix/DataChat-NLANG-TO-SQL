from fastapi import APIRouter, HTTPException

from src.features.schema_manager.schemas import TableInfo
from src.features.schema_manager.service import schema_manager

router = APIRouter(prefix="/schema", tags=["schema"])


@router.get("/tables", response_model=list[str])
async def list_tables() -> list[str]:
    catalog = await schema_manager.load()
    return list(catalog)


@router.get("/ddl", response_model=TableInfo)
async def table_ddl(table: str) -> TableInfo:
    catalog = await schema_manager.load()
    if table not in catalog:
        raise HTTPException(status_code=404, detail=f"Unknown table: {table}")
    return catalog[table]
