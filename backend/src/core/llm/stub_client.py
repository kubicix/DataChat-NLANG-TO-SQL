"""Deterministic offline LLM. Lets the whole agent + WS pipeline run (and CI test)
without Ollama. Detects intent (SQL generation vs. summary) from generic hint words
in the prompt, so it stays decoupled from the feature layer.
"""

from collections.abc import AsyncIterator

from src.core.llm.base import LLMClient, Message, StreamChunk

# Marker that only appears in the summary prompt's user message (build_summary_messages),
# never in the SQL-generation prompt — keeps intent detection unambiguous.
_SUMMARY_HINTS = ("sample data",)
_DEFAULT_SQL = "SELECT Name FROM artists ORDER BY ArtistId LIMIT 5"


class StubClient(LLMClient):
    def __init__(self, sql_responses: list[str] | None = None, summary: str | None = None):
        # A list lets tests script multiple attempts (e.g. bad SQL -> corrected SQL).
        self._sql_responses = list(sql_responses) if sql_responses else [_DEFAULT_SQL]
        self._summary = summary or "Here is a summary of the requested data."

    def _is_summary(self, messages: list[Message]) -> bool:
        blob = " ".join(m.get("content", "") for m in messages).lower()
        return any(hint in blob for hint in _SUMMARY_HINTS)

    def _next_sql(self) -> str:
        # Pop until one left, then keep returning the last (a successful query).
        return self._sql_responses.pop(0) if len(self._sql_responses) > 1 else self._sql_responses[0]

    async def generate(self, messages: list[Message]) -> str:
        return self._summary if self._is_summary(messages) else self._next_sql()

    async def stream(self, messages: list[Message]) -> AsyncIterator[StreamChunk]:
        yield StreamChunk("thinking", "Stub model: preparing response...")
        yield StreamChunk("content", await self.generate(messages))
