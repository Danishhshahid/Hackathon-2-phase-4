"""MCP Task models for the MCP Server and Task Tools."""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy import Column, JSON


class TaskStatus(str, Enum):
    """Enumeration of possible task statuses."""
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MCPTask(SQLModel, table=True):
    """Task entity representing a single unit of work that can be managed through MCP tools."""

    __tablename__ = "mcp_tasks"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Owner relationship
    user_id: UUID = Field(foreign_key="users.id", nullable=False)

    # Task details
    title: str = Field(max_length=500, nullable=False)
    description: Optional[str] = Field(max_length=5000)
    status: str = Field(default="pending", max_length=50, nullable=False) 

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Additional context
    metadata_: Optional[dict] = Field(default=None, sa_column=Column(JSON, name="metadata", nullable=True))

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    history: List["TaskHistory"] = Relationship(back_populates="task", sa_relationship_kwargs={"cascade": "all, delete-orphan"})


class TaskHistory(SQLModel, table=True):
    """TaskHistory entity representing the history of changes to a task (for audit trail)."""

    __tablename__ = "mcp_task_history"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Foreign key relationships
    task_id: UUID = Field(foreign_key="mcp_tasks.id", nullable=False)
    user_id: Optional[UUID] = Field(foreign_key="users.id")  # Optional since system might make changes

    # Change details
    status_change: str = Field(max_length=50, nullable=False)
    change_reason: Optional[str] = Field(max_length=1000)

    # Timestamp
    timestamp: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    task: "MCPTask" = Relationship(back_populates="history")
    user: Optional["User"] = Relationship()


class TaskCreate(SQLModel):
    """Request model for creating a new task."""
    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[str] = Field(default="pending", max_length=50)
    metadata_: Optional[dict] = Field(default=None)


class TaskUpdate(SQLModel):
    """Request model for updating an existing task."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[str] = Field(default=None, max_length=50)
    metadata_: Optional[dict] = Field(default=None)


class TaskResponse(SQLModel):
    """Response model for task info."""
    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime
    metadata_: Optional[dict]