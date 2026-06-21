from src.core.db.adapter import DatabaseAdapter
from src.core.db.sqlite_adapter import SQLiteAdapter
from src.core.exceptions import UnsupportedDialectError


def get_adapter(database_url: str) -> DatabaseAdapter:
    """Pick the adapter from the DATABASE_URL scheme (e.g. ``sqlite+aiosqlite://``).

    To add MySQL: implement MySQLAdapter and register it here.
    """
    scheme = database_url.split(":", 1)[0].split("+", 1)[0].lower()
    if scheme == "sqlite":
        return SQLiteAdapter()
    raise UnsupportedDialectError(f"No adapter registered for dialect '{scheme}'")
