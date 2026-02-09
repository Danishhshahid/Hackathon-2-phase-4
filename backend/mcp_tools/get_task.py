"""MCP Tool for retrieving tasks."""
import asyncio
from typing import Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from ..src.services.mcp_tool_service import MCPToolService, MCPToolServiceError
from ..src.models.mcp_task import TaskResponse


async def get_task_tool(
    user_id: UUID,
    parameters: Dict[str, Any],
    session: AsyncSession
) -> Dict[str, Any]:
    """
    MCP tool for retrieving tasks.

    Args:
        user_id: The ID of the authenticated user
        parameters: Dictionary containing task retrieval parameters
        session: Database session for query operations

    Returns:
        Dictionary containing the result of the task retrieval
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

        # Execute the tool to get the task
        result = await tool_service.execute_get_task(
            session=session,
            user_id=user_id,
            task_id=task_uuid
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
                "message": f"Unexpected error during task retrieval: {str(e)}"
            }
        }


# Mock function to simulate the MCP tool invocation
# In a real implementation, this would be connected to the MCP server
async def mock_invoke_get_task(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock function to simulate the MCP tool invocation for testing purposes.

    Args:
        parameters: Dictionary containing task retrieval parameters

    Returns:
        Dictionary containing the result of the mock tool invocation
    """
    # This is a placeholder for demonstration purposes
    # Actual implementation would connect to the MCP server
    return {
        "success": True,
        "message": "Task retrieval tool invoked successfully (mock)",
        "parameters_received": parameters
    }