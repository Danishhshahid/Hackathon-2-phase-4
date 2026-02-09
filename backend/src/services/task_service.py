"""Task service - business logic for task operations."""
import logging
from datetime import datetime
from uuid import UUID
from typing import Optional
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from ..models.task import ProjectTask, TaskCreate, TaskUpdate

# Configure logger
logger = logging.getLogger(__name__)


class TaskService:
    """Service class for task-related business logic.

    Handles all task operations with user ownership enforcement.
    All methods filter by user_id to ensure data isolation.
    """

    @staticmethod
    async def create_task(
        session: AsyncSession,
        user_id: str,
        task_data: TaskCreate
    ) -> ProjectTask:
        """Create a new task for a user.

        Args:
            session: Database session
            user_id: Owner identifier
            task_data: Task creation data (title, description)

        Returns:
            Task: Created task with generated id and timestamps

        Example:
            task = await TaskService.create_task(
                session, "user_123", TaskCreate(title="New task")
            )
        """
        logger.info(f"Creating task for user_id={user_id}, title={task_data.title}")
        task = ProjectTask(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            is_completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)
        logger.info(f"Task created successfully: task_id={task.id}, user_id={user_id}")
        return task

    @staticmethod
    async def list_tasks(
        session: AsyncSession,
        user_id: str
    ) -> list[ProjectTask]:
        """List all tasks for a user, ordered by creation date (newest first).

        Args:
            session: Database session
            user_id: Owner identifier

        Returns:
            list[Task]: List of tasks owned by the user

        Example:
            tasks = await TaskService.list_tasks(session, "user_123")
        """
        logger.info(f"Listing tasks for user_id={user_id}")
        statement = (
            select(ProjectTask)
            .where(ProjectTask.user_id == user_id)
            .order_by(ProjectTask.created_at.desc())
        )
        result = await session.exec(statement)
        tasks = result.all()
        logger.info(f"Found {len(tasks)} tasks for user_id={user_id}")
        return tasks

    @staticmethod
    async def get_task_by_id(
        session: AsyncSession,
        task_id: UUID,
        user_id: str
    ) -> Optional[ProjectTask]:
        """Get a specific task by ID with ownership verification.

        Args:
            session: Database session
            task_id: Task unique identifier
            user_id: Owner identifier

        Returns:
            Optional[Task]: Task if found and owned by user, None otherwise

        Example:
            task = await TaskService.get_task_by_id(
                session, task_id, "user_123"
            )
        """
        statement = select(ProjectTask).where(
            ProjectTask.id == task_id,
            ProjectTask.user_id == user_id
        )
        result = await session.exec(statement)
        return result.first()

    @staticmethod
    async def update_task(
        session: AsyncSession,
        task_id: UUID,
        user_id: str,
        task_data: TaskUpdate
    ) -> Optional[ProjectTask]:
        """Update a task with ownership verification.

        Args:
            session: Database session
            task_id: Task unique identifier
            user_id: Owner identifier
            task_data: Task update data (title, description)

        Returns:
            Optional[Task]: Updated task if found and owned by user, None otherwise

        Example:
            task = await TaskService.update_task(
                session, task_id, "user_123",
                TaskUpdate(title="Updated title")
            )
        """
        logger.info(f"Updating task: task_id={task_id}, user_id={user_id}")
        task = await TaskService.get_task_by_id(session, task_id, user_id)
        if not task:
            logger.warning(f"Task not found or not owned: task_id={task_id}, user_id={user_id}")
            return None

        # Update only provided fields
        if task_data.title is not None:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description

        task.updated_at = datetime.utcnow()
        session.add(task)
        await session.commit()
        await session.refresh(task)
        logger.info(f"Task updated successfully: task_id={task_id}, user_id={user_id}")
        return task

    @staticmethod
    async def toggle_completion(
        session: AsyncSession,
        task_id: UUID,
        user_id: str
    ) -> Optional[ProjectTask]:
        """Toggle task completion status with ownership verification.

        Args:
            session: Database session
            task_id: Task unique identifier
            user_id: Owner identifier

        Returns:
            Optional[Task]: Updated task if found and owned by user, None otherwise

        Example:
            task = await TaskService.toggle_completion(
                session, task_id, "user_123"
            )
        """
        logger.info(f"Toggling completion: task_id={task_id}, user_id={user_id}")
        task = await TaskService.get_task_by_id(session, task_id, user_id)
        if not task:
            logger.warning(f"Task not found or not owned: task_id={task_id}, user_id={user_id}")
            return None

        task.is_completed = not task.is_completed
        task.updated_at = datetime.utcnow()
        session.add(task)
        await session.commit()
        await session.refresh(task)
        logger.info(f"Task completion toggled: task_id={task_id}, is_completed={task.is_completed}")
        return task

    @staticmethod
    async def delete_task(
        session: AsyncSession,
        task_id: UUID,
        user_id: str
    ) -> bool:
        """Delete a task with ownership verification.

        Args:
            session: Database session
            task_id: Task unique identifier
            user_id: Owner identifier

        Returns:
            bool: True if task was deleted, False if not found or not owned

        Example:
            deleted = await TaskService.delete_task(
                session, task_id, "user_123"
            )
        """
        logger.info(f"Deleting task: task_id={task_id}, user_id={user_id}")
        task = await TaskService.get_task_by_id(session, task_id, user_id)
        if not task:
            logger.warning(f"Task not found or not owned: task_id={task_id}, user_id={user_id}")
            return False

        await session.delete(task)
        await session.commit()
        logger.info(f"Task deleted successfully: task_id={task_id}, user_id={user_id}")
        return True
