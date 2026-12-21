import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.ollama_client import OllamaClient, OllamaUnavailableError
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation import ConversationService


router = APIRouter(prefix="/api", tags=["chat"])


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/chat", response_model=None)
async def chat(request: Request, payload: ChatRequest) -> ChatResponse | StreamingResponse:
    ollama: OllamaClient = request.app.state.ollama
    service: ConversationService = request.app.state.conversation_service

    conversation_id = payload.conversation_id
    if conversation_id is None:
        conversation_id = service.create_conversation(payload.message)
    elif not service.conversation_exists(conversation_id):
        raise HTTPException(status_code=404, detail="Conversation not found")

    service.add_message(conversation_id, "user", payload.message)
    history = service.get_history(conversation_id)

    if not payload.stream:
        try:
            response_text = "".join([chunk async for chunk in ollama.stream_chat(history)])
        except OllamaUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        service.add_message(conversation_id, "assistant", response_text)
        return ChatResponse(conversation_id=conversation_id, response=response_text)

    async def event_stream() -> AsyncIterator[str]:
        chunks: list[str] = []
        try:
            async for chunk in ollama.stream_chat(history):
                chunks.append(chunk)
                yield sse("delta", {"content": chunk})
        except OllamaUnavailableError as exc:
            yield sse("error", {"detail": str(exc)})
            return

        response_text = "".join(chunks)
        service.add_message(conversation_id, "assistant", response_text)
        yield sse(
            "done",
            {"conversation_id": conversation_id, "response": response_text},
        )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
