"""Conversation model for the MCP Server and Task Tools."""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON


class Conversation(SQLModel, table=True):
    """Conversation entity representing a single conversational thread with message history and user context."""

    __tablename__ = "conversations"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Owner relationship
    user_id: UUID = Field(foreign_key="users.id", nullable=False)

    # Conversation details
    title: Optional[str] = Field(default=None, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    message_count: int = Field(default=0)
    metadata_: Optional[dict] = Field(default=None, sa_column=Column(JSON, name="metadata", nullable=True))

    # Relationships
    user: "User" = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")


class ConversationCreate(SQLModel):
    """Request model for creating a new conversation."""
    user_id: UUID
    title: Optional[str] = Field(default=None, max_length=255)
    metadata_: Optional[dict] = Field(default=None)


class ConversationUpdate(SQLModel):
    """Request model for updating a conversation."""
    title: Optional[str] = Field(default=None, max_length=255)
    metadata_: Optional[dict] = Field(default=None)


class ConversationResponse(SQLModel):
    """Response model for conversation info."""
    id: UUID
    user_id: UUID
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int
    metadata_: Optional[dict]