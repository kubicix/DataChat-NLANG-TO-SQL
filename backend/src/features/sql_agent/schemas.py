from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    sql: str | None
    columns: list[str]
    rows: list[dict]
    summary: str
    attempts: int
    error: str | None = None
