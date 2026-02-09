"""MCP server API for the MCP Server and Task Tools."""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from .deps import get_current_user
from ..database import get_session
from ..models.user import User
from ..models.mcp_task import TaskCreate, TaskUpdate
from ..services.mcp_tool_service import MCPToolService, MCPToolServiceError
from ..services.mcp_task_service import MCPTaskService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/tools/create_task", summary="Create a new task via MCP tool")
async def mcp_create_task(
    params: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Dict[str, Any]:
    """MCP tool endpoint for creating tasks.

    Args:
        params: Dictionary containing task creation parameters
        current_user: Authenticated user making the request
        session: Database session for persistence

    Returns:
        Dict containing the created task details or error information
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Execute the create task tool
        result = await tool_service.execute_create_task(
            session=session,
            user_id=current_user.id,
            task_data=TaskCreate(**params)
        )

        return result

    except MCPToolServiceError as e:
        logger.error(f"MCP create task error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "tool_error", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in MCP create task: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"type": "internal_error", "message": f"Unexpected error: {str(e)}"}
        )


@router.post("/tools/get_task", summary="Get a task via MCP tool")
async def mcp_get_task(
    params: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Dict[str, Any]:
    """MCP tool endpoint for retrieving tasks.

    Args:
        params: Dictionary containing task retrieval parameters
        current_user: Authenticated user making the request
        session: Database session for retrieval

    Returns:
        Dict containing the task details or error information
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Execute the get task tool
        result = await tool_service.execute_get_task(
            session=session,
            user_id=current_user.id,
            task_id=UUID(params.get("task_id"))
        )

        return result

    except MCPToolServiceError as e:
        logger.error(f"MCP get task error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "tool_error", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in MCP get task: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"type": "internal_error", "message": f"Unexpected error: {str(e)}"}
        )


@router.post("/tools/update_task", summary="Update a task via MCP tool")
async def mcp_update_task(
    params: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Dict[str, Any]:
    """MCP tool endpoint for updating tasks.

    Args:
        params: Dictionary containing task update parameters
        current_user: Authenticated user making the request
        session: Database session for update

    Returns:
        Dict containing the updated task details or error information
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Execute the update task tool
        result = await tool_service.execute_update_task(
            session=session,
            user_id=current_user.id,
            task_id=UUID(params.get("task_id")),
            task_update=TaskUpdate(**params.get("updates", {}))
        )

        return result

    except MCPToolServiceError as e:
        logger.error(f"MCP update task error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "tool_error", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in MCP update task: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"type": "internal_error", "message": f"Unexpected error: {str(e)}"}
        )


@router.post("/tools/delete_task", summary="Delete a task via MCP tool")
async def mcp_delete_task(
    params: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Dict[str, Any]:
    """MCP tool endpoint for deleting tasks.

    Args:
        params: Dictionary containing task deletion parameters
        current_user: Authenticated user making the request
        session: Database session for deletion

    Returns:
        Dict containing the deletion result or error information
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Execute the delete task tool
        result = await tool_service.execute_delete_task(
            session=session,
            user_id=current_user.id,
            task_id=UUID(params.get("task_id"))
        )

        return result

    except MCPToolServiceError as e:
        logger.error(f"MCP delete task error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "tool_error", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in MCP delete task: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"type": "internal_error", "message": f"Unexpected error: {str(e)}"}
        )


@router.post("/tools/list_tasks", summary="List user tasks via MCP tool")
async def mcp_list_tasks(
    params: Dict[str, Any] = {},
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Dict[str, Any]:
    """MCP tool endpoint for listing tasks.

    Args:
        params: Dictionary containing optional filtering parameters
        current_user: Authenticated user making the request
        session: Database session for retrieval

    Returns:
        Dict containing the list of tasks or error information
    """
    try:
        # Initialize the tool service
        tool_service = MCPToolService()

        # Execute the list tasks tool
        result = await tool_service.execute_list_tasks(
            session=session,
            user_id=current_user.id,
            filters=params
        )

        return result

    except MCPToolServiceError as e:
        logger.error(f"MCP list tasks error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"type": "tool_error", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in MCP list tasks: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"type": "internal_error", "message": f"Unexpected error: {str(e)}"}
        )


@router.get("/", summary="MCP Server Info")
async def mcp_server_info():
    """Basic info about the MCP server and available tools."""
    return {
        "service": "MCP Task Management Server",
        "version": "1.0.0",
        "available_tools": [
            "create_task",
            "get_task",
            "update_task",
            "delete_task",
            "list_tasks"
        ],
        "status": "operational"
    }
