from fastapi import APIRouter, HTTPException, Request

from app.models import ModelListResponse
from app.ollama_client import OllamaClient, OllamaUnavailableError


router = APIRouter(prefix="/api", tags=["models"])


@router.get("/models", response_model=ModelListResponse)
async def models(request: Request) -> ModelListResponse:
    ollama: OllamaClient = request.app.state.ollama
    try:
        available = await ollama.get_models()
    except OllamaUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return ModelListResponse(models=available)
