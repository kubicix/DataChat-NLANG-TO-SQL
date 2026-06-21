from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.features.sql_agent.agent_logic import SqlAgent
from src.features.sql_agent.schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])
_agent = SqlAgent()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    return await _agent.run(req.question)


@router.websocket("/ws/chat")
async def ws_chat(ws: WebSocket) -> None:
    await ws.accept()
    try:
        while True:
            payload = await ws.receive_json()
            question = (payload or {}).get("question", "").strip()
            if not question:
                continue
            async for ev in _agent.stream(question):
                await ws.send_json(ev)
    except WebSocketDisconnect:
        return
