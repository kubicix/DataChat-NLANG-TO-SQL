import json
from collections.abc import AsyncIterator

import httpx

from src.config.ollama_host import resolve_ollama_base_url
from src.config.settings import settings
from src.core.llm.base import LLMClient, Message, StreamChunk

_TIMEOUT = httpx.Timeout(connect=5.0, read=300.0, write=10.0, pool=5.0)


class OllamaClient(LLMClient):
    """Talks to Ollama's /api/chat. Requests the reasoning channel via think=True."""

    def __init__(self, model: str | None = None, base_url: str | None = None):
        self.model = model or settings.OLLAMA_MODEL
        self.base_url = (base_url or resolve_ollama_base_url()).rstrip("/")

    def _payload(self, messages: list[Message], stream: bool) -> dict:
        return {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "think": True,
        }

    async def generate(self, messages: list[Message]) -> str:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.post(
                f"{self.base_url}/api/chat", json=self._payload(messages, stream=False)
            )
            resp.raise_for_status()
            return resp.json()["message"].get("content", "")

    async def stream(self, messages: list[Message]) -> AsyncIterator[StreamChunk]:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            async with client.stream(
                "POST", f"{self.base_url}/api/chat", json=self._payload(messages, stream=True)
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.strip():
                        continue
                    msg = json.loads(line).get("message", {})
                    if thinking := msg.get("thinking"):
                        yield StreamChunk("thinking", thinking)
                    if content := msg.get("content"):
                        yield StreamChunk("content", content)
