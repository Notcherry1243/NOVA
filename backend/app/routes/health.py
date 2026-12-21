from fastapi import APIRouter, Request

from app.ollama_client import OllamaClient


router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health(request: Request) -> dict:
    ollama: OllamaClient = request.app.state.ollama
    ollama_running, model_available, message = await ollama.check_status()
    return {
        "status": "ok" if ollama_running and model_available else "degraded",
        "backend": "ok",
        "ollama": {
            "running": ollama_running,
            "model": ollama.model,
            "model_available": model_available,
            "message": message,
        },
    }
