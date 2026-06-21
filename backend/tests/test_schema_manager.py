from src.features.schema_manager.pruning import select_relevant_tables
from src.features.schema_manager.service import schema_manager


async def test_catalog_loads_and_filters_internal():
    catalog = await schema_manager.load(force=True)
    assert "invoices" in catalog
    assert "customers" in catalog
    assert all(not name.startswith("sqlite_") for name in catalog)


async def test_ddl_has_table_and_fk():
    catalog = await schema_manager.load()
    ddl = catalog["invoices"].ddl
    assert "CREATE TABLE invoices" in ddl
    assert "FOREIGN KEY" in ddl


async def test_small_schema_returns_all_tables():
    catalog = await schema_manager.load()
    # Chinook is under SMALL_SCHEMA_LIMIT -> full schema regardless of language.
    selected = select_relevant_tables("ülkelere göre satış", catalog)
    assert set(selected) == set(catalog)
