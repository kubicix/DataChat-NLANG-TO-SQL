"""WebSocket event contract for the agent stream.

Event types:
- thinking       : live model reasoning chunk        {text}
- schema_pruned  : tables selected for the question   {tables}
- sql_generated  : validated SQL ready to run         {sql}
- executing      : query is running                   {sql}
- correcting     : self-correction triggered          {attempt, error}
- result         : query rows + columns               {columns, rows}
- summary        : final natural-language answer       {text}
- error          : unrecoverable failure              {detail}
- done           : stream finished                    {attempts}
"""


def event(type_: str, data: dict | None = None) -> dict:
    return {"type": type_, "data": data or {}}
