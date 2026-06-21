from src.config.settings import settings
from src.core.llm.base import LLMClient
from src.core.llm.ollama_client import OllamaClient
from src.core.llm.stub_client import StubClient


def get_llm_client() -> LLMClient:
    if settings.LLM_PROVIDER == "stub":
        return StubClient()
    return OllamaClient()
