"""In-memory session store. Kept behind a small interface so a DB-backed store can
replace it later without touching the router.
"""

import uuid

from src.features.chat_history.schemas import ChatMessage, Session


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create(self) -> Session:
        sid = uuid.uuid4().hex
        session = Session(id=sid)
        self._sessions[sid] = session
        return session

    def get(self, session_id: str) -> Session | None:
        return self._sessions.get(session_id)

    def list_ids(self) -> list[str]:
        return list(self._sessions)

    def add_message(self, session_id: str, role: str, content: str) -> ChatMessage | None:
        session = self._sessions.get(session_id)
        if session is None:
            return None
        message = ChatMessage(role=role, content=content)
        session.messages.append(message)
        return message


store = SessionStore()
