"""Task service for the MCP Server and Task Tools."""
from typing import List, Optional
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from datetime import datetime

from ..models.mcp_task import MCPTask, TaskCreate, TaskUpdate, TaskHistory
from ..models.user import User
from ..models.mcp_tool_invocation import MCPToolInvocation


class TaskServiceError(Exception):
    """Base exception for TaskService."""
    pass


class MCPTaskService:
    """Service for handling Task operations in the MCP Server."""

    async def create_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_create: TaskCreate
    ) -> MCPTask:
        """Create a new task for the user."""
        # Create the task instance
        task = MCPTask(
            user_id=user_id,
            title=task_create.title,
            description=task_create.description,
            status=task_create.status or "pending",
            metadata_=task_create.metadata_
        )

        # Add to session and commit
        session.add(task)
        await session.commit()
        await session.refresh(task)

        return task

    async def get_task(
        self,
        session: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ) -> Optional[MCPTask]:
        """Get a specific task for a user."""
        statement = select(MCPTask).where(
            MCPTask.id == task_id,
            MCPTask.user_id == user_id
        )
        result = await session.exec(statement)
        return result.first()

    async def get_tasks(
        self,
        session: AsyncSession,
        user_id: UUID
    ) -> List[MCPTask]:
        """Get all tasks for a user."""
        statement = select(MCPTask).where(MCPTask.user_id == user_id).order_by(MCPTask.created_at.desc())
        result = await session.exec(statement)
        return result.all()

    async def update_task(
        self,
        session: AsyncSession,
        task_id: UUID,
        user_id: UUID,
        task_update: TaskUpdate
    ) -> Optional[MCPTask]:
        """Update a task for a user."""
        # Get the task
        statement = select(MCPTask).where(
            MCPTask.id == task_id,
            MCPTask.user_id == user_id
        )
        result = await session.exec(statement)
        task = result.first()

        if not task:
            raise TaskServiceError("Task not found or user unauthorized")

        # Update the task with provided values
        if task_update.title is not None:
            task.title = task_update.title
        if task_update.description is not None:
            task.description = task_update.description
        if task_update.status is not None:
            task.status = task_update.status
        if task_update.metadata_ is not None:
            task.metadata_ = task_update.metadata_

        # Update the timestamp
        task.updated_at = datetime.utcnow()

        # Commit changes
        session.add(task)
        await session.commit()
        await session.refresh(task)

        return task

    async def delete_task(
        self,
        session: AsyncSession,
        task_id: UUID,
        user_id: UUID
    ) -> bool:
        """Delete a task for a user."""
        # Get the task
        statement = select(MCPTask).where(
            MCPTask.id == task_id,
            MCPTask.user_id == user_id
        )
        result = await session.exec(statement)
        task = result.first()

        if not task:
            raise TaskServiceError("Task not found or user unauthorized")

        # Delete the task
        await session.delete(task)
        await session.commit()

        return True

    async def create_task_history(
        self,
        session: AsyncSession,
        task_id: UUID,
        user_id: UUID,
        status_change: str,
        change_reason: Optional[str] = None
    ) -> TaskHistory:
        """Create a history record for a task change."""
        history = TaskHistory(
            task_id=task_id,
            user_id=user_id,
            status_change=status_change,
            change_reason=change_reason
        )

        session.add(history)
        await session.commit()
        await session.refresh(history)

        return history
