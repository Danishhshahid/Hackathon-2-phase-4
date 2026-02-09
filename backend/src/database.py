"""Database connection and session management for the MCP Server and Task Tools."""
import os
from typing import AsyncIterator
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession as SQLAlchemyAsyncSession
from sqlalchemy.pool import AsyncAdaptedQueuePool
from contextlib import asynccontextmanager

from .config import config


# Create async engine with connection pooling
# Update database URL to use asyncpg for PostgreSQL
database_url = config.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
# Remove query parameters that asyncpg doesn't support in URL
if "?" in database_url:
    base_url = database_url.split("?")[0]
else:
    base_url = database_url

# Create async engine with proper configuration
engine = create_async_engine(
    base_url,
    echo=config.DEBUG,
    poolclass=AsyncAdaptedQueuePool,
    pool_size=config.MAX_CONNECTIONS,
    max_overflow=20,
    pool_recycle=3600,  # Recycle connections after 1 hour
    pool_pre_ping=True,  # Verify connections before using
    connect_args={
        "server_settings": {
            "application_name": "mcp-task-tools",
        }
    }
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Dependency for getting async database sessions.

    Yields:
        AsyncSession: Database session for use in route handlers.
    """
    async with AsyncSession(engine, expire_on_commit=False) as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize the database with required tables."""
    from sqlmodel import SQLModel

    # Import all models to ensure they're registered with SQLModel metadata
    from .models.user import User  # noqa: F401
    from .models.mcp_task import MCPTask, TaskHistory  # noqa: F401
    from .models.mcp_tool_invocation import MCPToolInvocation  # noqa: F401

    async with engine.begin() as conn:
        # Create all tables defined in SQLModel models
        await conn.run_sync(SQLModel.metadata.create_all)


# For backward compatibility with older imports
async def get_db_session():
    """Backward compatible function name for getting database sessions."""
    async with AsyncSession(engine, expire_on_commit=False) as session:
        try:
            yield session
        finally:
            await session.close()