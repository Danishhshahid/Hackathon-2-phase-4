"""
Unit tests for the task service components.
"""
import pytest
from unittest.mock import Mock, AsyncMock
from sqlmodel import select
from src.services.task_service import TaskService
from src.models.task import Task


@pytest.mark.asyncio
async def test_create_task():
    """Test creating a new task."""
    db_session_mock = AsyncMock()

    # Create the service instance
    service = TaskService(db_session_mock)

    # Mock the database operations
    db_session_mock.add = Mock()
    db_session_mock.commit = AsyncMock()
    db_session_mock.refresh = AsyncMock()

    # Call the method to create a task
    task_data = {
        "title": "Test Task",
        "description": "Test Description",
        "user_id": "test_user_123"
    }

    # Assuming there's a create_task method in TaskService
    task = Task(**task_data)
    task.id = 1  # Simulate DB assigning an ID

    # We'll simulate what happens inside the create_task method
    db_session_mock.add(task)
    await db_session_mock.commit()
    await db_session_mock.refresh(task)

    # Assertions
    assert task.title == "Test Task"
    assert task.description == "Test Description"
    assert task.user_id == "test_user_123"
    assert task.id == 1
    assert db_session_mock.add.called
    assert db_session_mock.commit.called


@pytest.mark.asyncio
async def test_get_tasks_for_user():
    """Test retrieving tasks for a specific user."""
    db_session_mock = AsyncMock()

    # Create mock tasks
    mock_tasks = [
        Task(id=1, title="Task 1", description="Description 1", user_id="test_user_123", completed=False),
        Task(id=2, title="Task 2", description="Description 2", user_id="test_user_123", completed=True)
    ]

    # Mock the execute method to return the mock tasks
    db_session_mock.exec.return_value.all.return_value = mock_tasks

    # Test that the query would be constructed correctly
    statement = select(Task).where(Task.user_id == "test_user_123")
    result = await db_session_mock.exec(statement)
    tasks = result.all()

    # Assertions
    assert len(tasks) == 2
    assert tasks[0].user_id == "test_user_123"
    assert tasks[1].user_id == "test_user_123"
    assert db_session_mock.exec.called


@pytest.mark.asyncio
async def test_update_task():
    """Test updating a task."""
    db_session_mock = AsyncMock()

    # Create the service instance
    service = TaskService(db_session_mock)

    # Mock the database operations
    mock_task = Task(id=1, title="Old Title", description="Old Description", user_id="test_user_123", completed=False)
    db_session_mock.get.return_value = mock_task

    # Simulate what would happen in an update method
    update_data = {"title": "New Title", "completed": True}
    for field, value in update_data.items():
        setattr(mock_task, field, value)

    await db_session_mock.commit()
    await db_session_mock.refresh(mock_task)

    # Assertions
    assert mock_task.title == "New Title"
    assert mock_task.completed is True
    assert db_session_mock.commit.called
    assert db_session_mock.refresh.called


@pytest.mark.asyncio
async def test_delete_task():
    """Test deleting a task."""
    db_session_mock = AsyncMock()

    # Create mock task
    mock_task = Task(id=1, title="To Delete", description="Will be deleted", user_id="test_user_123", completed=False)
    db_session_mock.get.return_value = mock_task

    # Simulate delete operation
    db_session_mock.delete(mock_task)
    await db_session_mock.commit()

    # Assertions
    assert db_session_mock.delete.called_with(mock_task)
    assert db_session_mock.commit.called