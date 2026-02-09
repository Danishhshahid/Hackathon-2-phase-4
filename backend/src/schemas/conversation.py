"""Conversation request/response schemas."""
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


class ConversationResponse(BaseModel):
    """Response schema for a single conversation."""
    id: UUID
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int


class GetConversationResponse(BaseModel):
    """Response schema for getting a conversation with its messages."""
    id: UUID
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    messages: List[Dict[str, Any]]


class ListConversationsResponse(BaseModel):
    """Response schema for listing conversations."""
    conversations: List[ConversationResponse]
    pagination: Dict[str, Any]


class DeleteConversationResponse(BaseModel):
    """Response schema for deleting a conversation."""
    success: bool
    message: str