"""MCP Tool for updating tasks."""
import asyncio
from typing import Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from ..src.services.mcp_tool_service import MCPToolService, MCPToolServiceError
from ..src.models.mcp_task import TaskUpdate


async def update_task_tool(
    user_id: UUID,
    parameters: Dict[str, Any],
    session: AsyncSession
) -> Dict[str, Any]:
    """
    MCP tool for updating tasks.

    Args:
        user_id: The ID of the authenticated user
        parameters: Dictionary containing task update parameters
        session: Database session for persistence operations

    Returns:
        Dictionary containing the result of the task update
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Validate required parameters
        if 'task_id' not in parameters:
            raise MCPToolServiceError("Missing required parameter: task_id")

        task_id = parameters.get('task_id')
        try:
            task_uuid = UUID(task_id)
        except ValueError:
            raise MCPToolServiceError(f"Invalid task_id format: {task_id}")

        # Create the task update object with provided parameters
        task_update_data = TaskUpdate(
            title=parameters.get('title'),
            description=parameters.get('description'),
            status=parameters.get('status'),
            metadata_=parameters.get('metadata')
        )

        # Execute the tool to update the task
        result = await tool_service.execute_update_task(
            session=session,
            user_id=user_id,
            task_id=task_uuid,
            task_update=task_update_data
        )

        if not result:
            return {
                "success": False,
                "error": {
                    "code": "NOT_FOUND",
                    "message": "Task not found or access denied"
                }
            }

        return {
            "success": True,
            "data": {
                "task": result.dict() if hasattr(result, 'dict') else result
            }
        }

    except MCPToolServiceError as e:
        # Handle tool-specific errors
        return {
            "success": False,
            "error": {
                "code": "TOOL_ERROR",
                "message": str(e)
            }
        }
    except Exception as e:
        # Handle unexpected errors
        return {
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": f"Unexpected error during task update: {str(e)}"
            }
        }


# Mock function to simulate the MCP tool invocation
# In a real implementation, this would be connected to the MCP server
async def mock_invoke_update_task(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock function to simulate the MCP tool invocation for testing purposes.

    Args:
        parameters: Dictionary containing task update parameters

    Returns:
        Dictionary containing the result of the mock tool invocation
    """
    # This is a placeholder for demonstration purposes
    # Actual implementation would connect to the MCP server
    return {
        "success": True,
        "message": "Task update tool invoked successfully (mock)",
        "parameters_received": parameters
    }