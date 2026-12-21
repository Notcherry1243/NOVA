from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    conversation_id: str | None = Field(default=None, max_length=128)
    message: str = Field(min_length=1, max_length=50_000)
    stream: bool = True


class ChatResponse(BaseModel):
    conversation_id: str
    response: str


class ChatStreamDone(BaseModel):
    conversation_id: str
    response: str


class ConversationMessage(BaseModel):
    role: str
    content: str
    created_at: str


class Conversation(BaseModel):
    conversation_id: str
    title: str | None
    created_at: str
    updated_at: str
    messages: list[ConversationMessage]


class ConversationSummary(BaseModel):
    conversation_id: str
    title: str | None
    created_at: str
    updated_at: str


class ConversationListResponse(BaseModel):
    conversations: list[ConversationSummary]
