"""MCP Tool for creating tasks."""
import asyncio
from typing import Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from ..src.services.mcp_tool_service import MCPToolService, MCPToolServiceError
from ..src.models.mcp_task import TaskCreate


async def create_task_tool(
    user_id: UUID,
    parameters: Dict[str, Any],
    session: AsyncSession
) -> Dict[str, Any]:
    """
    MCP tool for creating tasks.

    Args:
        user_id: The ID of the authenticated user
        parameters: Dictionary containing task creation parameters
        session: Database session for persistence operations

    Returns:
        Dictionary containing the result of the task creation
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Validate required parameters
        if 'title' not in parameters:
            raise MCPToolServiceError("Missing required parameter: title")

        # Create the task creation object
        task_create_data = TaskCreate(
            title=parameters.get('title'),
            description=parameters.get('description'),
            status=parameters.get('status', 'pending'),
            metadata_=parameters.get('metadata')
        )

        # Execute the tool to create the task
        result = await tool_service.execute_create_task(
            session=session,
            user_id=user_id,
            task_data=task_create_data
        )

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
                "message": f"Unexpected error during task creation: {str(e)}"
            }
        }


# Mock function to simulate the MCP tool invocation
# In a real implementation, this would be connected to the MCP server
async def mock_invoke_create_task(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock function to simulate the MCP tool invocation for testing purposes.

    Args:
        parameters: Dictionary containing task creation parameters

    Returns:
        Dictionary containing the result of the mock tool invocation
    """
    # This is a placeholder for demonstration purposes
    # Actual implementation would connect to the MCP server
    return {
        "success": True,
        "message": "Task creation tool invoked successfully (mock)",
        "parameters_received": parameters
    }