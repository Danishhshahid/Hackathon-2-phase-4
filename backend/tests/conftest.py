"""
Pytest configuration for backend tests.
"""
import pytest
import asyncio
from unittest.mock import AsyncMock


@pytest.fixture
def mock_db_session():
    """Mock database session for testing."""
    session = AsyncMock()
    session.add = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.delete = AsyncMock()
    session.exec = AsyncMock()
    return session


@pytest.fixture
def mock_async_client():
    """Mock async client for API testing."""
    client = AsyncMock()
    return client


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for all async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# Mark all async tests with asyncio
def pytest_configure(config):
    config.addinivalue_line(
        "markers", "asyncio: mark test as asynchronous"
    )