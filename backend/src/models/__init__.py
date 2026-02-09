"""Models package - exports all SQLModel entities."""
from .task import ProjectTask as LegacyTask, TaskCreate as LegacyTaskCreate, TaskUpdate as LegacyTaskUpdate, TaskResponse as LegacyTaskResponse
from .user import User
from .mcp_task import MCPTask, TaskCreate as MCPTaskCreate, TaskUpdate as MCPTaskUpdate, TaskResponse as MCPTaskResponse, TaskHistory as MCPTaskHistory
from .mcp_tool_invocation import MCPToolInvocation, MCPToolInvocationCreate, MCPToolInvocationUpdate, MCPToolInvocationResponse
from .conversation import Conversation, ConversationCreate, ConversationUpdate, ConversationResponse
from .message import Message, MessageCreate, MessageUpdate, MessageResponse, MessageRole

__all__ = [
    "LegacyTask",
    "LegacyTaskCreate",
    "LegacyTaskUpdate",
    "LegacyTaskResponse",
    "User",
    "MCPTask",
    "MCPTaskCreate",
    "MCPTaskUpdate",
    "MCPTaskResponse",
    "MCPTaskHistory",
    "MCPToolInvocation",
    "MCPToolInvocationCreate",
    "MCPToolInvocationUpdate",
    "MCPToolInvocationResponse",
    "Conversation",
    "ConversationCreate",
    "ConversationUpdate",
    "ConversationResponse",
    "Message",
    "MessageCreate",
    "MessageUpdate",
    "MessageResponse",
    "MessageRole"
]
