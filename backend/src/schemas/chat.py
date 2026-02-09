"""Chat request/response schemas."""
from typing import Dict, Any, Optional
from uuid import UUID
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    message: str = Field(..., min_length=1, max_length=10000, description="User's message content")
    conversation_id: Optional[UUID] = Field(None, description="Optional UUID for existing conversation, omit for new conversation")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Optional additional context")


class ChatResponseData(BaseModel):
    """Data portion of chat response."""
    conversation_id: UUID
    response: Dict[str, Any]  # Contains content, timestamp, role
    message_id: UUID
    status: str


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    success: bool
    data: ChatResponseData


class MessageResponse(BaseModel):
    """Schema for message in conversation history."""
    id: UUID
    role: str
    content: str
    timestamp: str