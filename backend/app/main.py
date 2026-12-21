import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import load_settings
from app.ollama_client import OllamaClient
from app.routes import chat, conversations, health, models
from app.services.conversation import ConversationService


logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = load_settings()
    app = FastAPI(title="NOVA Backend", version="1.0.0")
    app.state.settings = settings
    app.state.ollama = OllamaClient(
        settings.ollama_base_url,
        settings.ollama_model,
        settings.request_timeout_seconds,
    )
    app.state.conversation_service = ConversationService(settings.database_path)
    app.state.conversation_service.initialize()

    @app.middleware("http")
    async def request_size_limit(request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > settings.max_request_bytes:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request body is too large"},
            )
        return await call_next(request)

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled backend error", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    app.include_router(health.router)
    app.include_router(models.router)
    app.include_router(chat.router)
    app.include_router(conversations.router)
    return app


app = create_app()
