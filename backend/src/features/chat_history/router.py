from fastapi import APIRouter, HTTPException

from src.features.chat_history.schemas import ChatMessage, CreateMessage, Session
from src.features.chat_history.service import store

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=Session)
async def create_session() -> Session:
    return store.create()


@router.get("", response_model=list[str])
async def list_sessions() -> list[str]:
    return store.list_ids()


@router.get("/{session_id}", response_model=Session)
async def get_session(session_id: str) -> Session:
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session")
    return session


@router.post("/{session_id}/messages", response_model=ChatMessage)
async def add_message(session_id: str, body: CreateMessage) -> ChatMessage:
    message = store.add_message(session_id, body.role, body.content)
    if message is None:
        raise HTTPException(status_code=404, detail="Unknown session")
    return message
