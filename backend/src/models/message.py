"""Message model for the MCP Server and Task Tools."""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON
from enum import Enum


class MessageRole(str, Enum):
    """Enum for message roles (who sent the message)."""
    USER = "user"
    ASSISTANT = "assistant"


class Message(SQLModel, table=True):
    """Message entity representing an individual message in a conversation."""

    __tablename__ = "messages"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Foreign key relationships
    conversation_id: UUID = Field(foreign_key="conversations.id", nullable=False)
    user_id: Optional[UUID] = Field(foreign_key="users.id")  # Optional for assistant messages

    # Message content
    role: MessageRole = Field(sa_column_kwargs={"name": "role"}, nullable=False)
    content: str = Field(sa_column_kwargs={"name": "content"}, max_length=10000, nullable=False)

    # Timestamps
    timestamp: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Additional context
    metadata_: Optional[dict] = Field(default=None, sa_column=Column(JSON, name="metadata", nullable=True))

    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
    user: Optional["User"] = Relationship()


class MessageCreate(SQLModel):
    """Request model for creating a new message."""
    conversation_id: UUID
    user_id: Optional[UUID] = None  # Will be inferred from authenticated user if not provided for user messages
    role: MessageRole
    content: str = Field(min_length=1, max_length=10000)
    metadata_: Optional[dict] = Field(default=None)


class MessageUpdate(SQLModel):
    """Request model for updating a message."""
    content: Optional[str] = Field(default=None, min_length=1, max_length=10000)
    metadata_: Optional[dict] = Field(default=None)


class MessageResponse(SQLModel):
    """Response model for message info."""
    id: UUID
    conversation_id: UUID
    user_id: Optional[UUID]
    role: MessageRole
    content: str
    timestamp: datetime
    metadata_: Optional[dict]