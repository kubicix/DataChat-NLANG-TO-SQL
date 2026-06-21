"""Text-to-SQL agent as a LangGraph state machine with a self-correction loop.

Flow:
    prune -> generate -> [execute | correct] -> [summarize | correct] -> END
                            ^___________ correct (max N) ___________|

Streaming: nodes push typed events into an emitter (asyncio.Queue for WS, no-op for
HTTP). generate/correct/summarize stream the model's thinking channel live.
"""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import TypedDict

from langgraph.graph import END, StateGraph

from src.config.database import adapter, run_readonly_query
from src.config.settings import settings
from src.core.exceptions import GuardrailViolation, QueryExecutionError
from src.core.guardrails import validate_and_prepare_sql
from src.core.llm.base import LLMClient, Message
from src.core.llm.factory import get_llm_client
from src.features.schema_manager.pruning import select_relevant_tables
from src.features.schema_manager.service import schema_manager
from src.features.sql_agent.events import event
from src.features.sql_agent.prompt_templates import (
    build_correction_messages,
    build_sql_messages,
    build_summary_messages,
    extract_sql,
)
from src.features.sql_agent.schemas import ChatResponse

Emitter = Callable[[dict], Awaitable[None]]


class AgentState(TypedDict, total=False):
    question: str
    dialect: str
    schema_ddl: str
    sql: str
    attempt: int
    error: str | None
    rows: list[dict]
    columns: list[str]
    summary: str
    emit: Emitter
    max_corrections: int


async def _noop_emit(_: dict) -> None:
    return None


class SqlAgent:
    def __init__(self, llm: LLMClient | None = None):
        self._llm = llm or get_llm_client()
        self._graph = self._build_graph()

    # ---- nodes -------------------------------------------------------------

    async def _prune(self, state: AgentState) -> dict:
        catalog = await schema_manager.load()
        tables = select_relevant_tables(state["question"], catalog)
        await state["emit"](event("schema_pruned", {"tables": tables}))
        return {"schema_ddl": schema_manager.ddl_for(tables)}

    async def _generate(self, state: AgentState) -> dict:
        messages = build_sql_messages(state["question"], state["schema_ddl"], state["dialect"])
        return await self._produce_sql(state, messages)

    async def _correct(self, state: AgentState) -> dict:
        attempt = state.get("attempt", 0) + 1
        await state["emit"](event("correcting", {"attempt": attempt, "error": state.get("error")}))
        if attempt > state["max_corrections"]:
            return {"attempt": attempt}
        messages = build_correction_messages(
            state["question"], state["schema_ddl"], state["dialect"],
            state.get("sql", ""), state.get("error", ""),
        )
        result = await self._produce_sql(state, messages)
        result["attempt"] = attempt
        return result

    async def _produce_sql(self, state: AgentState, messages: list[Message]) -> dict:
        text = await self._run_llm(state, messages)
        raw_sql = extract_sql(text)
        try:
            safe_sql = validate_and_prepare_sql(raw_sql, state["dialect"], settings.QUERY_ROW_LIMIT)
        except GuardrailViolation as exc:
            return {"sql": raw_sql, "error": exc.message}
        await state["emit"](event("sql_generated", {"sql": safe_sql}))
        return {"sql": safe_sql, "error": None}

    async def _execute(self, state: AgentState) -> dict:
        await state["emit"](event("executing", {"sql": state["sql"]}))
        try:
            rows, columns = await run_readonly_query(state["sql"])
        except QueryExecutionError as exc:
            return {"error": exc.message}
        await state["emit"](event("result", {"columns": columns, "rows": rows}))
        return {"rows": rows, "columns": columns, "error": None}

    async def _summarize(self, state: AgentState) -> dict:
        messages = build_summary_messages(
            state["question"], state.get("sql", ""), state.get("rows", []), state.get("columns", [])
        )
        text = await self._run_llm(state, messages, stream_content_as="summary")
        return {"summary": text}

    async def _fail(self, state: AgentState) -> dict:
        await state["emit"](event("error", {"detail": state.get("error")}))
        return {
            "summary": "The query could not be run after several attempts. Could you rephrase the question?",
            "rows": [],
            "columns": [],
        }

    # ---- llm streaming helper ---------------------------------------------

    async def _run_llm(
        self, state: AgentState, messages: list[Message], stream_content_as: str | None = None
    ) -> str:
        emit = state["emit"]
        parts: list[str] = []
        async for chunk in self._llm.stream(messages):
            if chunk.kind == "thinking":
                await emit(event("thinking", {"text": chunk.text}))
            else:
                parts.append(chunk.text)
                if stream_content_as:
                    await emit(event(stream_content_as, {"text": chunk.text}))
        return "".join(parts)

    # ---- graph -------------------------------------------------------------

    def _build_graph(self):
        g = StateGraph(AgentState)
        g.add_node("prune", self._prune)
        g.add_node("generate", self._generate)
        g.add_node("execute", self._execute)
        g.add_node("correct", self._correct)
        g.add_node("summarize", self._summarize)
        g.add_node("fail", self._fail)

        g.set_entry_point("prune")
        g.add_edge("prune", "generate")
        g.add_conditional_edges("generate", _route_after_sql, ["execute", "correct"])
        g.add_conditional_edges("execute", _route_after_exec, ["summarize", "correct"])
        g.add_conditional_edges("correct", _route_after_correct, ["execute", "correct", "fail"])
        g.add_edge("summarize", END)
        g.add_edge("fail", END)
        return g.compile()

    # ---- public API --------------------------------------------------------

    def _initial_state(self, question: str, emit: Emitter) -> AgentState:
        return {
            "question": question,
            "dialect": adapter.dialect_name,
            "attempt": 0,
            "error": None,
            "emit": emit,
            "max_corrections": settings.AGENT_MAX_CORRECTIONS,
        }

    async def run(self, question: str) -> ChatResponse:
        final = await self._graph.ainvoke(self._initial_state(question, _noop_emit))
        return _to_response(final)

    async def stream(self, question: str) -> AsyncIterator[dict]:
        queue: asyncio.Queue[dict | None] = asyncio.Queue()

        async def emit(ev: dict) -> None:
            await queue.put(ev)

        async def runner() -> None:
            try:
                final = await self._graph.ainvoke(self._initial_state(question, emit))
                await queue.put(event("done", {"attempts": final.get("attempt", 0)}))
            except Exception as exc:  # surface unexpected failures to the client
                await queue.put(event("error", {"detail": str(exc)}))
            finally:
                await queue.put(None)

        task = asyncio.create_task(runner())
        try:
            while (ev := await queue.get()) is not None:
                yield ev
        finally:
            await task


def _route_after_sql(state: AgentState) -> str:
    return "correct" if state.get("error") else "execute"


def _route_after_exec(state: AgentState) -> str:
    return "correct" if state.get("error") else "summarize"


def _route_after_correct(state: AgentState) -> str:
    if state.get("attempt", 0) > state["max_corrections"]:
        return "fail"
    return "correct" if state.get("error") else "execute"


def _to_response(state: AgentState) -> ChatResponse:
    return ChatResponse(
        sql=state.get("sql"),
        columns=state.get("columns", []),
        rows=state.get("rows", []),
        summary=state.get("summary", ""),
        attempts=state.get("attempt", 0),
        error=state.get("error"),
    )
