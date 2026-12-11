"""Prompt building for the Text-to-SQL agent. Dialect is injected dynamically so the
same templates work across SQLite (now) and MySQL (later). All prompts are in English.
"""

import json
import re

from src.core.llm.base import Message

_SQL_BLOCK = re.compile(r"```(?:sql)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
_SUMMARY_ROW_SAMPLE = 50


def extract_sql(text: str) -> str:
    """Pull the SQL out of a ```sql block, or use the whole text as a fallback."""
    match = _SQL_BLOCK.search(text)
    raw = match.group(1) if match else text
    return raw.strip().rstrip(";").strip()


def _sql_system_prompt(dialect: str) -> str:
    return f"""You are an expert {dialect} SQL analyst. Convert the user's question into
exactly ONE read-only SQL query, using ONLY the tables and columns in the provided schema.

Rules:
- Output exactly ONE statement, and it must be a single SELECT.
  Never use INSERT, UPDATE, DELETE, DROP, ALTER, or any write operation.
- Never use semicolons or multiple statements. A UNION / UNION ALL counts as one
  statement and is allowed.
- Use only the given table and column names. Do not invent names.
- For "top / highest / most" questions, use ORDER BY ... DESC with LIMIT.
- For broad or overview questions (e.g. "what data do we have?"), return a single query
  that summarizes the database — typically the row count per table joined with UNION ALL.
- Be decisive. Do not deliberate at length. Reply with ONE ```sql code block and nothing else.

Examples:
Question: Show the top 5 customers by revenue.
```sql
SELECT c.CustomerId, c.FirstName, c.LastName, SUM(i.Total) AS revenue
FROM customers c JOIN invoices i ON i.CustomerId = c.CustomerId
GROUP BY c.CustomerId ORDER BY revenue DESC LIMIT 5
```

Question: Total sales by country.
```sql
SELECT BillingCountry AS country, SUM(Total) AS total_sales
FROM invoices GROUP BY BillingCountry ORDER BY total_sales DESC
```

Question: What data do we have?
```sql
SELECT 'artists' AS table_name, COUNT(*) AS row_count FROM artists
UNION ALL SELECT 'albums', COUNT(*) FROM albums
UNION ALL SELECT 'tracks', COUNT(*) FROM tracks
UNION ALL SELECT 'customers', COUNT(*) FROM customers
UNION ALL SELECT 'invoices', COUNT(*) FROM invoices
ORDER BY row_count DESC
```"""


def build_sql_messages(question: str, schema_ddl: str, dialect: str) -> list[Message]:
    user = f"Schema:\n{schema_ddl}\n\nQuestion: {question}"
    return [
        {"role": "system", "content": _sql_system_prompt(dialect)},
        {"role": "user", "content": user},
    ]


def build_correction_messages(
    question: str, schema_ddl: str, dialect: str, failed_sql: str, error: str
) -> list[Message]:
    user = (
        f"Schema:\n{schema_ddl}\n\nQuestion: {question}\n\n"
        f"Your previous query failed:\n```sql\n{failed_sql}\n```\n"
        f"Error: {error}\n\n"
        "Fix the error and return ONE corrected query in a single ```sql block. "
        "Remember: exactly one SELECT statement, no semicolons."
    )
    return [
        {"role": "system", "content": _sql_system_prompt(dialect)},
        {"role": "user", "content": user},
    ]


def build_summary_messages(
    question: str, sql: str, rows: list[dict], columns: list[str]
) -> list[Message]:
    sample = rows[:_SUMMARY_ROW_SAMPLE]
    system = (
        "You are a data analyst. Summarize the SQL results below in clear, concise English "
        "to directly answer the user's question. Highlight the key numbers. Keep your response "
        "extremely brief (maximum 2-3 sentences). Do not repeat the table row by row, and do not "
        "include introductory or conversational filler."
    )
    user = (
        f"Question: {question}\n"
        f"Executed SQL:\n{sql}\n"
        f"Columns: {columns}\n"
        f"Total rows: {len(rows)}\n"
        f"Sample data (first {len(sample)}):\n{json.dumps(sample, ensure_ascii=False, default=str)}"
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
