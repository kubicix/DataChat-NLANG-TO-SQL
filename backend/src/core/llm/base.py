"""LLM client interface.

Streaming separates the model's reasoning ("thinking" channel) from the final
answer ("content"), so the WebSocket layer can show live "AI is thinking..." logs.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass

Message = dict[str, str]  # {"role": "system"|"user"|"assistant", "content": ...}


@dataclass
class StreamChunk:
    kind: str  # "thinking" | "content"
    text: str


class LLMClient(ABC):
    @abstractmethod
    async def generate(self, messages: list[Message]) -> str:
        """Return the full answer (non-streaming)."""
        ...

    @abstractmethod
    def stream(self, messages: list[Message]) -> AsyncIterator[StreamChunk]:
        """Yield StreamChunk pieces as the model produces them."""
        ...
