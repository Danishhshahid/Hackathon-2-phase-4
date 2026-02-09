"""Main application entry point for the MCP Server and Task Tools."""
import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add the backend/src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from .database import init_db
from .config import config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    config.validate()
    await init_db()
    yield
    # Shutdown


# Create FastAPI application
app = FastAPI(
    title="MCP Server and Task Tools",
    description="Stateless conversational backend with OpenAI Agents SDK integration",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Add allow_credentials=True if you need to send cookies
)

# Import and include API routers
from .api.mcp_server import router as mcp_router
app.include_router(mcp_router, prefix="/mcp", tags=["MCP Tools"])

from .api.auth import router as auth_router
app.include_router(auth_router, prefix="/api", tags=["Auth"])

from .routes.chat import router as chat_router
app.include_router(chat_router, prefix="/api", tags=["Chat"])

from .routes.conversations import router as conversations_router
app.include_router(conversations_router, prefix="/api/conversations", tags=["Conversations"])

from .routes.tasks import router as tasks_router
app.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])


@app.get("/")
async def root():
    """Root endpoint for the application."""
    return {
        "message": "Welcome to the MCP Server and Task Tools API",
        "version": "1.0.0",
        "endpoints": {
            "mcp_tools": "/mcp",
            "conversations": "/api/conversations",
            "auth": "/api/auth",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": config.ENVIRONMENT,
        "service": "mcp-server-task-tools"
    }
