from datetime import datetime

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str  # user | assistant
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CreateMessage(BaseModel):
    role: str
    content: str


class Session(BaseModel):
    id: str
    messages: list[ChatMessage] = []
