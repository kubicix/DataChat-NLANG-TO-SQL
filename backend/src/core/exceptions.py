"""Domain exceptions + FastAPI handlers."""

from fastapi import Request
from fastapi.responses import JSONResponse


class DataChatError(Exception):
    """Base for all app domain errors."""

    status_code = 500

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class UnsupportedDialectError(DataChatError):
    status_code = 400


class GuardrailViolation(DataChatError):
    """Generated SQL failed the read-only safety checks."""

    status_code = 422


class QueryExecutionError(DataChatError):
    """SQL executed against the DB but failed (syntax, unknown column, ...)."""

    status_code = 400


async def datachat_error_handler(request: Request, exc: DataChatError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "detail": exc.message},
    )
