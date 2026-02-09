"""MCP Tool for deleting tasks."""
import asyncio
from typing import Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from ..src.services.mcp_tool_service import MCPToolService, MCPToolServiceError


async def delete_task_tool(
    user_id: UUID,
    parameters: Dict[str, Any],
    session: AsyncSession
) -> Dict[str, Any]:
    """
    MCP tool for deleting tasks.

    Args:
        user_id: The ID of the authenticated user
        parameters: Dictionary containing task deletion parameters
        session: Database session for persistence operations

    Returns:
        Dictionary containing the result of the task deletion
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

        # Execute the tool to delete the task
        success = await tool_service.execute_delete_task(
            session=session,
            user_id=user_id,
            task_id=task_uuid
        )

        if not success:
            return {
                "success": False,
                "error": {
                    "code": "NOT_FOUND",
                    "message": "Task not found or access denied"
                }
            }

        return {
            "success": True,
            "message": "Task deleted successfully"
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
                "message": f"Unexpected error during task deletion: {str(e)}"
            }
        }


# Mock function to simulate the MCP tool invocation
# In a real implementation, this would be connected to the MCP server
async def mock_invoke_delete_task(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock function to simulate the MCP tool invocation for testing purposes.

    Args:
        parameters: Dictionary containing task deletion parameters

    Returns:
        Dictionary containing the result of the mock tool invocation
    """
    # This is a placeholder for demonstration purposes
    # Actual implementation would connect to the MCP server
    return {
        "success": True,
        "message": "Task deletion tool invoked successfully (mock)",
        "parameters_received": parameters
    }