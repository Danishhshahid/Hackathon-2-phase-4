"""MCP Tool Service for handling MCP-compliant tool operations."""
from typing import Dict, Any, Optional
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
import logging
from datetime import datetime

from .mcp_task_service import MCPTaskService, TaskServiceError
from .auth_service import AuthService
from ..models.mcp_task import TaskCreate, TaskUpdate
from ..models.mcp_tool_invocation import MCPToolInvocation, MCPToolInvocationCreate


class MCPToolServiceError(Exception):
    """Custom exception for MCPToolService operations."""
    pass


class MCPToolService:
    """Service for handling MCP-compliant tool operations for task management."""

    def __init__(self):
        """Initialize the MCPToolService with required dependencies."""
        self.logger = logging.getLogger(__name__)
        self.task_service = MCPTaskService()
        self.auth_service = AuthService()

    async def execute_create_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_data: TaskCreate
    ) -> Optional[Dict[str, Any]]:
        """
        Execute the create task tool operation.

        Args:
            session: Database session for persistence
            user_id: ID of the user requesting the operation
            task_data: Task creation data

        Returns:
            Dictionary containing the created task data or None if failed
        """
        try:
            # Create the task using the task service
            created_task = await self.task_service.create_task(
                session=session,
                user_id=user_id,
                task_create=task_data
            )

            # Log the tool invocation
            tool_invocation = MCPToolInvocationCreate(
                user_id=user_id,
                tool_name="create_task",
                parameters=task_data.dict(),
                result=created_task.dict() if hasattr(created_task, 'dict') else created_task,
                status="success"
            )

            # Create tool invocation record
            tool_invocation_record = MCPToolInvocation(
                user_id=tool_invocation.user_id,
                tool_name=tool_invocation.tool_name,
                parameters=tool_invocation.parameters,
                result=tool_invocation.result,
                status=tool_invocation.status
            )

            session.add(tool_invocation_record)
            await session.commit()

            return created_task.dict() if hasattr(created_task, 'dict') else created_task

        except TaskServiceError as e:
            self.logger.error(f"Error in create_task tool: {str(e)}")
            raise MCPToolServiceError(f"Task creation failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error in create_task tool: {str(e)}")
            raise MCPToolServiceError(f"Unexpected error during task creation: {str(e)}")

    async def execute_get_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Execute the get task tool operation.

        Args:
            session: Database session for query
            user_id: ID of the user requesting the operation
            task_id: ID of the task to retrieve

        Returns:
            Dictionary containing the task data or None if not found/accessible
        """
        try:
            # Get the task using the task service
            task = await self.task_service.get_task(
                session=session,
                task_id=task_id,
                user_id=user_id
            )

            if not task:
                return None

            # Log the tool invocation
            tool_invocation = MCPToolInvocation(
                user_id=user_id,
                tool_name="get_task",
                parameters={"task_id": str(task_id)},
                result=task.dict() if hasattr(task, 'dict') else task,
                status="success"
            )

            session.add(tool_invocation)
            await session.commit()

            return task.dict() if hasattr(task, 'dict') else task

        except TaskServiceError as e:
            self.logger.error(f"Error in get_task tool: {str(e)}")
            raise MCPToolServiceError(f"Task retrieval failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error in get_task tool: {str(e)}")
            raise MCPToolServiceError(f"Unexpected error during task retrieval: {str(e)}")

    async def execute_update_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: UUID,
        task_update: TaskUpdate
    ) -> Optional[Dict[str, Any]]:
        """
        Execute the update task tool operation.

        Args:
            session: Database session for persistence
            user_id: ID of the user requesting the operation
            task_id: ID of the task to update
            task_update: Task update data

        Returns:
            Dictionary containing the updated task data or None if not found/accessible
        """
        try:
            # Update the task using the task service
            updated_task = await self.task_service.update_task(
                session=session,
                task_id=task_id,
                user_id=user_id,
                task_update=task_update
            )

            if not updated_task:
                return None

            # Log the tool invocation
            tool_invocation = MCPToolInvocation(
                user_id=user_id,
                tool_name="update_task",
                parameters={"task_id": str(task_id), "updates": task_update.dict()},
                result=updated_task.dict() if hasattr(updated_task, 'dict') else updated_task,
                status="success"
            )

            session.add(tool_invocation)
            await session.commit()

            return updated_task.dict() if hasattr(updated_task, 'dict') else updated_task

        except TaskServiceError as e:
            self.logger.error(f"Error in update_task tool: {str(e)}")
            raise MCPToolServiceError(f"Task update failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error in update_task tool: {str(e)}")
            raise MCPToolServiceError(f"Unexpected error during task update: {str(e)}")

    async def execute_delete_task(
        self,
        session: AsyncSession,
        user_id: UUID,
        task_id: UUID
    ) -> bool:
        """
        Execute the delete task tool operation.

        Args:
            session: Database session for persistence
            user_id: ID of the user requesting the operation
            task_id: ID of the task to delete

        Returns:
            Boolean indicating if the task was successfully deleted
        """
        try:
            # Attempt to delete the task using the task service
            success = await self.task_service.delete_task(
                session=session,
                task_id=task_id,
                user_id=user_id
            )

            if success:
                # Log the successful tool invocation
                tool_invocation = MCPToolInvocation(
                    user_id=user_id,
                    tool_name="delete_task",
                    parameters={"task_id": str(task_id)},
                    result={"message": "Task deleted successfully"},
                    status="success"
                )

                session.add(tool_invocation)
                await session.commit()

            return success

        except TaskServiceError as e:
            self.logger.error(f"Error in delete_task tool: {str(e)}")
            raise MCPToolServiceError(f"Task deletion failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error in delete_task tool: {str(e)}")
            raise MCPToolServiceError(f"Unexpected error during task deletion: {str(e)}")

    async def execute_list_tasks(
        self,
        session: AsyncSession,
        user_id: UUID,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute the list tasks tool operation.

        Args:
            session: Database session for query
            user_id: ID of the user requesting the operation
            filters: Optional dictionary of filter parameters

        Returns:
            Dictionary containing the list of tasks and pagination info
        """
        try:
            # Get tasks using the task service
            tasks = await self.task_service.get_tasks(
                session=session,
                user_id=user_id
            )

            # Log the tool invocation
            tool_invocation = MCPToolInvocation(
                user_id=user_id,
                tool_name="list_tasks",
                parameters={"filters": filters or {}},
                result={"tasks": [task.dict() if hasattr(task, 'dict') else task for task in tasks], "total_count": len(tasks)},
                status="success"
            )

            session.add(tool_invocation)
            await session.commit()

            return {
                "tasks": [task.dict() if hasattr(task, 'dict') else task for task in tasks],
                "total_count": len(tasks)
            }

        except TaskServiceError as e:
            self.logger.error(f"Error in list_tasks tool: {str(e)}")
            raise MCPToolServiceError(f"Task listing failed: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error in list_tasks tool: {str(e)}")
            raise MCPToolServiceError(f"Unexpected error during task listing: {str(e)}")

    async def validate_tool_parameters(
        self,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> bool:
        """
        Validate the parameters for a specific MCP tool.

        Args:
            tool_name: Name of the tool to validate parameters for
            parameters: Dictionary of parameters to validate

        Returns:
            Boolean indicating if parameters are valid
        """
        required_params = {
            "create_task": ["title"],
            "get_task": ["task_id"],
            "update_task": ["task_id"],
            "delete_task": ["task_id"],
            "list_tasks": []
        }

        if tool_name not in required_params:
            raise MCPToolServiceError(f"Unknown tool: {tool_name}")

        for param in required_params[tool_name]:
            if param not in parameters:
                raise MCPToolServiceError(f"Missing required parameter '{param}' for tool '{tool_name}'")

        # Additional validation for specific tools
        if tool_name in ["get_task", "update_task", "delete_task"] and "task_id" in parameters:
            try:
                UUID(parameters["task_id"])  # Validate UUID format
            except ValueError:
                raise MCPToolServiceError(f"Invalid UUID format for task_id: {parameters['task_id']}")

        return True

    async def handle_tool_error(
        self,
        session: AsyncSession,
        user_id: UUID,
        tool_name: str,
        parameters: Dict[str, Any],
        error: Exception
    ) -> Dict[str, Any]:
        """
        Handle an error in tool execution and log it appropriately.

        Args:
            session: Database session for logging
            user_id: ID of the user who invoked the tool
            tool_name: Name of the tool that had an error
            parameters: Parameters that were passed to the tool
            error: Exception that occurred

        Returns:
            Dictionary containing error information
        """
        self.logger.error(f"Error in {tool_name} tool: {str(error)}")

        # Log the failed tool invocation
        error_invocation = MCPToolInvocation(
            user_id=user_id,
            tool_name=tool_name,
            parameters=parameters,
            result=None,
            status="failed",
            error_details={
                "error_type": type(error).__name__,
                "error_message": str(error),
                "timestamp": datetime.utcnow().isoformat()
            }
        )

        session.add(error_invocation)
        await session.commit()

        return {
            "success": False,
            "error": {
                "type": "tool_execution_error",
                "message": f"Tool execution failed: {str(error)}"
            }
        }