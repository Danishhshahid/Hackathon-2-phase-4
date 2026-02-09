"""Task schemas for request/response validation in the MCP Server and Task Tools."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


class TaskRequest(BaseModel):
    """Request schema for creating or updating tasks."""
    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[str] = Field(default="pending", max_length=50)
    metadata_: Optional[Dict[str, Any]] = Field(default=None, alias="metadata")


class TaskResponse(BaseModel):
    """Response schema for task data."""
    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime
    metadata_: Optional[Dict[str, Any]] = Field(default=None, alias="metadata")

    class Config:
        populate_by_name = True


class TaskUpdateRequest(BaseModel):
    """Request schema for updating task fields."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[str] = Field(default=None, max_length=50)
    metadata_: Optional[Dict[str, Any]] = Field(default=None, alias="metadata")

    class Config:
        populate_by_name = True


class ListTasksResponse(BaseModel):
    """Response schema for listing tasks."""
    tasks: List[TaskResponse]
    total_count: int
    page: int
    limit: int
    has_more: bool


class CreateTaskResponse(BaseModel):
    """Response schema for task creation."""
    success: bool
    task: TaskResponse
    message: str = "Task created successfully"


class GetTaskResponse(BaseModel):
    """Response schema for retrieving a task."""
    success: bool
    task: Optional[TaskResponse] = None


class UpdateTaskResponse(BaseModel):
    """Response schema for task updates."""
    success: bool
    task: Optional[TaskResponse] = None
    message: Optional[str] = None


class DeleteTaskResponse(BaseModel):
    """Response schema for task deletion."""
    success: bool
    message: str


class TaskValidationError(BaseModel):
    """Schema for task validation errors."""
    field: str
    issue: str
    code: str = "VALIDATION_ERROR"


class TaskErrorResponse(BaseModel):
    """Schema for task operation errors."""
    success: bool = False
    error: str
    error_code: str
    details: Optional[List[TaskValidationError]] = None