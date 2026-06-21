"""Read-only SQL guardrail.

Parses the model-generated SQL with sqlglot (dialect-aware) and rejects anything
that is not a single read-only SELECT. Also enforces a row LIMIT. This is the first
layer of defense; the DB connection is also read-only (see core/db adapters).
"""

import sqlglot
from sqlglot import expressions as exp

from src.core.exceptions import GuardrailViolation

# Statement types that must never reach the database.
_FORBIDDEN = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command,  # TRUNCATE, ATTACH, VACUUM, GRANT, ... parsed as Command
    exp.Pragma,
    exp.Set,
)


def validate_and_prepare_sql(sql: str, dialect: str, row_limit: int) -> str:
    """Return safe, limited SQL or raise GuardrailViolation."""
    try:
        statements = [s for s in sqlglot.parse(sql, read=dialect) if s is not None]
    except Exception as exc:  # sqlglot.ParseError and friends
        raise GuardrailViolation(f"SQL ayrıştırılamadı: {exc}") from exc

    if len(statements) != 1:
        raise GuardrailViolation("Yalnızca tek bir sorgu çalıştırılabilir.")

    stmt = statements[0]

    if any(stmt.find_all(*_FORBIDDEN)):
        raise GuardrailViolation("Yalnızca salt-okunur SELECT sorgularına izin verilir.")

    if stmt.find(exp.Select) is None:
        raise GuardrailViolation("Sorgu bir SELECT içermelidir.")

    return _ensure_limit(stmt, row_limit).sql(dialect=dialect)


def _ensure_limit(stmt: exp.Expression, row_limit: int) -> exp.Expression:
    if isinstance(stmt, exp.Select):
        if stmt.args.get("limit") is None:
            return stmt.limit(row_limit)
        return stmt
    # UNION or other select-bearing expression: wrap so the cap always applies.
    return exp.select("*").from_(stmt.subquery("_capped")).limit(row_limit)
