"""Conversation service for the MCP Server and Task Tools."""
from typing import List, Optional
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, func
from datetime import datetime

from ..models.conversation import Conversation, ConversationCreate, ConversationUpdate
from ..models.message import Message
from ..models.user import User


class ConversationServiceError(Exception):
    """Base exception for ConversationService operations."""
    pass


class ConversationService:
    """Service for handling conversation-related operations."""

    async def get_conversations(
        self,
        session: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Conversation]:
        """Get all conversations for a user with pagination support.

        Args:
            session: Database session for query execution
            user_id: ID of the user whose conversations to retrieve
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return (for pagination)

        Returns:
            List of conversations for the user
        """
        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await session.exec(statement)
        return result.all()

    async def get_conversation(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> Optional[Conversation]:
        """Get a specific conversation for a user.

        Args:
            session: Database session for query execution
            conversation_id: ID of the conversation to retrieve
            user_id: ID of the user requesting the conversation

        Returns:
            Conversation if found and owned by the user, None otherwise
        """
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        result = await session.exec(statement)
        return result.first()

    async def create_conversation(
        self,
        session: AsyncSession,
        user_id: UUID,
        conversation_data: ConversationCreate
    ) -> Conversation:
        """Create a new conversation for a user.

        Args:
            session: Database session for creation
            user_id: ID of the user creating the conversation
            conversation_data: Data for the new conversation

        Returns:
            Created conversation object
        """
        conversation = Conversation(
            user_id=user_id,
            title=conversation_data.title,
            metadata_=conversation_data.metadata_
        )

        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

        return conversation

    async def update_conversation(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
        conversation_data: ConversationUpdate
    ) -> Optional[Conversation]:
        """Update a conversation for a user.

        Args:
            session: Database session for update
            conversation_id: ID of the conversation to update
            user_id: ID of the user updating the conversation
            conversation_data: Updated data for the conversation

        Returns:
            Updated conversation object if successful, None if not found
        """
        conversation = await self.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if not conversation:
            return None

        # Update the conversation with provided values
        if conversation_data.title is not None:
            conversation.title = conversation_data.title
        if conversation_data.metadata_ is not None:
            conversation.metadata_ = conversation_data.metadata_

        # Update the timestamp
        conversation.updated_at = datetime.utcnow()

        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

        return conversation

    async def delete_conversation(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> bool:
        """Delete a conversation for a user.

        Args:
            session: Database session for deletion
            conversation_id: ID of the conversation to delete
            user_id: ID of the user deleting the conversation

        Returns:
            True if deletion was successful, False if conversation not found
        """
        conversation = await self.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if not conversation:
            return False

        await session.delete(conversation)
        await session.commit()

        return True

    async def get_conversation_messages(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> List[Message]:
        """Get all messages for a conversation belonging to a user.

        Args:
            session: Database session for query execution
            conversation_id: ID of the conversation whose messages to retrieve
            user_id: ID of the user requesting the messages

        Returns:
            List of messages in the conversation if user has access, empty list otherwise
        """
        # First verify the user has access to the conversation
        conversation = await self.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if not conversation:
            return []

        # Get messages for the conversation
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.asc())
        )
        result = await session.exec(statement)
        return result.all()

    async def update_conversation_message_count(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID
    ) -> Optional[int]:
        """Update the message count in a conversation based on actual message count.

        Args:
            session: Database session for query execution
            conversation_id: ID of the conversation to update
            user_id: ID of the user who owns the conversation

        Returns:
            New message count if successful, None if conversation not found
        """
        # Verify the user has access to the conversation
        conversation = await self.get_conversation(
            session=session,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if not conversation:
            return None

        # Count messages in the conversation
        count_statement = select(func.count(Message.id)).where(
            Message.conversation_id == conversation_id
        )
        result = await session.exec(count_statement)
        message_count = result.one()

        # Update the conversation's message count
        conversation.message_count = message_count
        conversation.updated_at = datetime.utcnow()

        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

        return message_count

    async def create_message(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_id: UUID,
        role: str,
        content: str,
        metadata: Optional[dict] = None
    ) -> Message:
        """Create a new message in a conversation.

        Args:
            session: Database session
            conversation_id: ID of the conversation
            user_id: ID of the user
            role: Message role (user or assistant)
            content: Message content
            metadata: Optional metadata

        Returns:
            Created message
        """
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            metadata_=metadata
        )
        session.add(message)
        await session.commit()
        await session.refresh(message)
        return message

    async def update_conversation_timestamp(
        self,
        session: AsyncSession,
        conversation_id: UUID
    ) -> None:
        """Update the updated_at timestamp of a conversation.

        Args:
            session: Database session
            conversation_id: ID of the conversation
        """
        statement = select(Conversation).where(Conversation.id == conversation_id)
        result = await session.exec(statement)
        conversation = result.first()
        if conversation:
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)
            await session.commit()