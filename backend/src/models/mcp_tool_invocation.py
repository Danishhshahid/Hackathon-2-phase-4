"""MCP Tool Invocation model for tracking MCP tool usage in the MCP Server and Task Tools."""
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON
import json


class MCPToolInvocation(SQLModel, table=True):
    """MCPToolInvocation entity representing a single invocation of an MCP tool."""

    __tablename__ = "mcp_tool_invocations"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # User relationship
    user_id: UUID = Field(foreign_key="users.id", nullable=False)

    # Tool information
    tool_name: str = Field(max_length=255, nullable=False)  # Name of the MCP tool that was invoked

    # Invocation parameters and result
    parameters: dict = Field(default={}, sa_column=Column(JSON, name="parameters_json", nullable=False))
    result: Optional[dict] = Field(default=None, sa_column=Column(JSON, name="result_json", nullable=True))

    # Status and timestamps
    status: str = Field(default="processing", max_length=50, nullable=False)  # Status: success, failed, processing
    timestamp: datetime = Field(default_factory=datetime.utcnow, nullable=False)  # When the tool was invoked

    # Error details (if applicable)
    error_details: Optional[dict] = Field(default=None, sa_column=Column(JSON, name="error_details_json", nullable=True))

    # Relationships
    user: "User" = Relationship(back_populates="mcp_tool_invocations")


class MCPToolInvocationCreate(SQLModel):
    """Request model for creating a new MCP tool invocation record."""
    user_id: UUID
    tool_name: str = Field(min_length=1, max_length=255)
    parameters: dict = Field(default={})
    status: str = Field(default="processing", max_length=50)
    result: Optional[dict] = Field(default=None)
    error_details: Optional[dict] = Field(default=None)


class MCPToolInvocationUpdate(SQLModel):
    """Request model for updating an MCP tool invocation record."""
    parameters: Optional[dict] = Field(default=None)
    result: Optional[dict] = Field(default=None)
    status: Optional[str] = Field(default=None, max_length=50)
    error_details: Optional[dict] = Field(default=None)


class MCPToolInvocationResponse(SQLModel):
    """Response model for MCP tool invocation info."""
    id: UUID
    user_id: UUID
    tool_name: str
    parameters: dict
    result: Optional[dict]
    status: str
    timestamp: datetime
    error_details: Optional[dict]