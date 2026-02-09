"""User model for the MCP Server and Task Tools."""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class User(SQLModel, table=True):
    """User entity representing an authenticated user of the system."""

    __tablename__ = "users"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # User info
    name: Optional[str] = Field(default=None, max_length=255)
    email: str = Field(index=True, unique=True, nullable=False, max_length=255)
    password_hash: str = Field(nullable=False, max_length=255)
    is_active: bool = Field(default=True)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    tasks: list["MCPTask"] = Relationship(back_populates="user", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    mcp_tool_invocations: list["MCPToolInvocation"] = Relationship(back_populates="user", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    conversations: list["Conversation"] = Relationship(back_populates="user", sa_relationship_kwargs={"cascade": "all, delete-orphan"})


class UserCreate(SQLModel):
    """Request model for creating a new user."""
    name: Optional[str] = Field(default=None, max_length=255)
    email: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=8, max_length=255)
    is_active: bool = Field(default=True)


class UserUpdate(SQLModel):
    """Request model for updating a user."""
    email: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = Field(default=None)


class UserResponse(SQLModel):
    """Response model for user info."""
    id: UUID
    name: Optional[str]
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
