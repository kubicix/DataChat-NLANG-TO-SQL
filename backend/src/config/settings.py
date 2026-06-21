from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App configuration, loaded from environment / .env."""

    PROJECT_NAME: str = "DataChat"
    ENVIRONMENT: str = "development"

    # Database — adapter is chosen from the URL scheme (see core/db/factory.py).
    DATABASE_URL: str = "sqlite+aiosqlite:///./chinook.db"

    # LLM
    LLM_PROVIDER: str = "ollama"  # ollama | stub
    OLLAMA_MODEL: str = "gemma4:12b"
    OLLAMA_BASE_URL: str = ""  # empty -> resolve at runtime (WSL gateway / localhost)

    # Agent / query limits
    AGENT_MAX_CORRECTIONS: int = 2
    QUERY_ROW_LIMIT: int = 500
    QUERY_TIMEOUT_SECONDS: int = 15

    # API
    CORS_ORIGINS: str = "http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
