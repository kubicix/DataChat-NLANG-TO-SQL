import pytest

from src.core.exceptions import GuardrailViolation
from src.core.guardrails import validate_and_prepare_sql

DIALECT = "sqlite"
LIMIT = 500


def prep(sql: str) -> str:
    return validate_and_prepare_sql(sql, DIALECT, LIMIT)


def test_select_passes_and_gets_limit():
    out = prep("SELECT Name FROM artists")
    assert "LIMIT 500" in out.upper()


def test_existing_limit_preserved():
    out = prep("SELECT Name FROM artists LIMIT 3")
    assert "LIMIT 3" in out.upper()
    assert "500" not in out


def test_cte_select_allowed():
    out = prep("WITH a AS (SELECT 1 AS x) SELECT x FROM a")
    assert "SELECT" in out.upper()


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO artists (Name) VALUES ('x')",
        "UPDATE artists SET Name='x' WHERE ArtistId=1",
        "DELETE FROM artists",
        "DROP TABLE artists",
        "ALTER TABLE artists ADD COLUMN c TEXT",
        "CREATE TABLE t (id INT)",
        "SELECT 1; DROP TABLE artists",  # stacked
        "PRAGMA query_only = OFF",
    ],
)
def test_forbidden_rejected(sql):
    with pytest.raises(GuardrailViolation):
        prep(sql)


def test_garbage_rejected():
    with pytest.raises(GuardrailViolation):
        prep("not a sql statement at all ;;;")
