"""Dynamic schema pruning.

Scores tables against the user's question by lexical overlap on table + column
names, returning only the top-K DDL so the model gets a small, focused context.
Lexical now; the interface can later swap in embeddings without touching callers.

Small schemas are sent whole: lexical scoring is unreliable when the question is in
one language (Turkish) and the schema is in another (English), and a schema this size
fits Gemma's context comfortably. Pruning kicks in only past SMALL_SCHEMA_LIMIT.
"""

import re

from src.features.schema_manager.schemas import TableInfo

SMALL_SCHEMA_LIMIT = 15

_TOKEN_RE = re.compile(r"[a-zA-Z]+")


def _tokens(text: str) -> set[str]:
    return {w.lower() for w in _TOKEN_RE.findall(text) if len(w) > 2}


def _table_tokens(table: TableInfo) -> set[str]:
    toks = _tokens(table.name)
    for col in table.columns:
        toks |= _tokens(col.name)
    return toks


def select_relevant_tables(
    question: str, catalog: dict[str, TableInfo], top_k: int = 6
) -> list[str]:
    if len(catalog) <= SMALL_SCHEMA_LIMIT:
        return list(catalog)

    q_tokens = _tokens(question)
    if not q_tokens:
        return list(catalog)[:top_k]

    scored = [
        (name, len(q_tokens & _table_tokens(table)))
        for name, table in catalog.items()
    ]
    scored.sort(key=lambda x: x[1], reverse=True)

    relevant = [name for name, score in scored if score > 0][:top_k]
    # Never send an empty schema: fall back to the first few tables.
    return relevant or [name for name, _ in scored[:top_k]]
