"""
Unit tests for the chat service components.
"""
import pytest
from unittest.mock import Mock, AsyncMock
from src.services.conversation_service import ConversationService
from src.services.agent_service import AgentService
from src.models.message import Message


@pytest.mark.asyncio
async def test_create_conversation():
    """Test creating a new conversation."""
    db_session_mock = AsyncMock()

    # Create the service instance
    service = ConversationService(db_session_mock)

    # Mock the database operations
    db_session_mock.add = Mock()
    db_session_mock.commit = AsyncMock()
    db_session_mock.refresh = AsyncMock()

    # Call the method to create a conversation
    conversation = await service.create_conversation(user_id="test_user_123")

    # Assertions
    assert conversation.user_id == "test_user_123"
    assert db_session_mock.add.called
    assert db_session_mock.commit.called


@pytest.mark.asyncio
async def test_add_message_to_conversation():
    """Test adding a message to a conversation."""
    db_session_mock = AsyncMock()

    # Create the service instance
    service = ConversationService(db_session_mock)

    # Mock the database operations
    db_session_mock.add = Mock()
    db_session_mock.commit = AsyncMock()
    db_session_mock.refresh = AsyncMock()

    # Create a mock conversation
    conversation = Mock()
    conversation.id = 1

    # Call the method to add a message
    message = await service.add_message(
        conversation_id=conversation.id,
        user_id="test_user_123",
        role="user",
        content="Hello, world!"
    )

    # Assertions
    assert message.content == "Hello, world!"
    assert message.role == "user"
    assert message.conversation_id == conversation.id
    assert db_session_mock.add.called
    assert db_session_mock.commit.called


def test_agent_service_initialization():
    """Test initializing the agent service."""
    agent_service = AgentService()

    # Basic assertions about the service
    assert hasattr(agent_service, 'send_message')
    assert callable(getattr(agent_service, 'send_message'))


@pytest.mark.asyncio
async def test_process_chat_message():
    """Test processing a chat message through the agent service."""
    # This is a more complex test that might require mocking the OpenAI API
    agent_service = AgentService()

    # For now, we'll just test that the method exists and can be called
    # with appropriate mocks in place
    assert hasattr(agent_service, 'send_message')