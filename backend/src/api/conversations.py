"""Conversations API routes for the MCP Server and Task Tools."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional
from uuid import UUID

from ..models.conversation import Conversation, ConversationResponse
from ..models.message import Message, MessageResponse
from ..models.user import User
from ..services.conversation_service import ConversationService
from .deps import get_current_user
from ..database import get_session


router = APIRouter()
conversation_service = ConversationService()


@router.get("/", response_model=List[ConversationResponse], summary="List user conversations")
async def list_conversations(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    skip: int = 0,
    limit: int = 20
) -> List[ConversationResponse]:
    """List all conversations for the authenticated user.

    Args:
        current_user: Authenticated user making the request
        session: Database session for query execution
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (for pagination)

    Returns:
        List of conversations for the user
    """
    try:
        conversations = await conversation_service.get_conversations(
            session=session,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )

        return [
            ConversationResponse(
                id=conv.id,
                user_id=conv.user_id,
                title=conv.title,
                created_at=conv.created_at,
                updated_at=conv.updated_at,
                message_count=conv.message_count,
                metadata_=conv.metadata_
            ) for conv in conversations
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversations: {str(e)}"
        )


@router.get("/{conversation_id}", response_model=ConversationResponse, summary="Get specific conversation")
async def get_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> ConversationResponse:
    """Get a specific conversation for the authenticated user.

    Args:
        conversation_id: ID of the conversation to retrieve
        current_user: Authenticated user making the request
        session: Database session for query execution

    Returns:
        The requested conversation if it belongs to the user
    """
    try:
        conversation = await conversation_service.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        return ConversationResponse(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=conversation.message_count,
            metadata_=conversation.metadata_
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation: {str(e)}"
        )


@router.delete("/{conversation_id}", summary="Delete specific conversation")
async def delete_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> dict:
    """Delete a specific conversation for the authenticated user.

    Args:
        conversation_id: ID of the conversation to delete
        current_user: Authenticated user making the request
        session: Database session for deletion

    Returns:
        Success message if deletion is successful
    """
    try:
        success = await conversation_service.delete_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting conversation: {str(e)}"
        )


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse], summary="Get conversation messages")
async def get_conversation_messages(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
) -> List[MessageResponse]:
    """Get all messages for a specific conversation.

    Args:
        conversation_id: ID of the conversation whose messages to retrieve
        current_user: Authenticated user making the request
        session: Database session for query execution

    Returns:
        List of messages in the conversation
    """
    try:
        # Verify conversation belongs to user
        conversation = await conversation_service.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        # Get messages for the conversation
        messages = await conversation_service.get_conversation_messages(
            session=session,
            conversation_id=conversation_id,
            user_id=current_user.id
        )

        return [
            MessageResponse(
                id=msg.id,
                conversation_id=msg.conversation_id,
                user_id=msg.user_id,
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp,
                metadata_=msg.metadata_
            ) for msg in messages
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation messages: {str(e)}"
        )