"""Conversations routes for the MCP Server and Task Tools."""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from pydantic import BaseModel

from ..database import get_session
from ..models.conversation import Conversation, ConversationCreate, ConversationUpdate
from ..models.message import Message
from ..models.user import User
from ..services.conversation_service import ConversationService
from ..api.deps import get_current_user


router = APIRouter()
conversation_service = ConversationService()

class ConversationCreateRequest(BaseModel):
    title: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ConversationUpdateRequest(BaseModel):
    title: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@router.get("/", response_model=List[Conversation])
async def list_user_conversations(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    skip: int = 0,
    limit: int = 20
) -> List[Conversation]:
    """List all conversations for the current user with pagination support.

    Args:
        current_user: The authenticated user whose conversations to list
        session: Database session for query execution
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (for pagination)

    Returns:
        List of conversations for the user

    Raises:
        HTTPException: If there's an error retrieving conversations
    """
    try:
        conversations = await conversation_service.get_conversations(
            session=session,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        return conversations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversations: {str(e)}"
        )


@router.post("/", response_model=Conversation)
async def create_conversation(
    payload: ConversationCreateRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Conversation:
    """Create a new conversation for the current user."""
    try:
        conversation = await conversation_service.create_conversation(
            session=session,
            user_id=current_user.id,
            conversation_data=ConversationCreate(
                user_id=current_user.id,
                title=payload.title,
                metadata_=payload.metadata
            )
        )
        return conversation
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating conversation: {str(e)}"
        )


@router.get("/{conversation_id}", response_model=Conversation)
async def get_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Conversation:
    """Get a specific conversation by ID.

    Args:
        conversation_id: The ID of the conversation to retrieve
        current_user: The authenticated user making the request
        session: Database session for query execution

    Returns:
        The requested conversation if it belongs to the user

    Raises:
        HTTPException: If the conversation doesn't exist or user doesn't have access
    """
    conversation = await conversation_service.get_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=current_user.id
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return conversation


@router.put("/{conversation_id}", response_model=Conversation)
async def update_conversation(
    conversation_id: UUID,
    payload: ConversationUpdateRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> Conversation:
    """Update a conversation's title or metadata."""
    try:
        updated = await conversation_service.update_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id,
            conversation_data=ConversationUpdate(
                title=payload.title,
                metadata_=payload.metadata
            )
        )

        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )

        return updated
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating conversation: {str(e)}"
        )


@router.get("/{conversation_id}/messages", response_model=List[Message])
async def list_conversation_messages(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> List[Message]:
    """List all messages for a specific conversation."""
    try:
        messages = await conversation_service.get_conversation_messages(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id
        )
        return messages
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation messages: {str(e)}"
        )


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> dict:
    """Delete a specific conversation by ID.

    Args:
        conversation_id: The ID of the conversation to delete
        current_user: The authenticated user making the request
        session: Database session for query execution

    Returns:
        Success message

    Raises:
        HTTPException: If the conversation doesn't exist or user doesn't have access
    """
    success = await conversation_service.delete_conversation(
        session=session,
        conversation_id=conversation_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return {"message": "Conversation deleted successfully"}
