from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat import Conversation, ConversationListResponse
from app.services.conversation import ConversationService


router = APIRouter(prefix="/api/conversations", tags=["conversations"])


def get_service(request: Request) -> ConversationService:
    return request.app.state.conversation_service


@router.get("", response_model=ConversationListResponse)
async def list_conversations(request: Request) -> ConversationListResponse:
    service = get_service(request)
    return ConversationListResponse(conversations=service.list_conversations())


@router.get("/{conversation_id}", response_model=Conversation)
async def get_conversation(conversation_id: str, request: Request) -> Conversation:
    service = get_service(request)
    conversation = service.get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return Conversation(**conversation)
