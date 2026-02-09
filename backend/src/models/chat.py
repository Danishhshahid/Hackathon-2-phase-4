"""Chat models for database (Consolidated)."""
from .conversation import Conversation, ConversationCreate
from .message import Message, MessageRole

# These are now just aliases to the primary models in conversation.py and message.py
# to avoid "Table already defined" errors while keeping backward compatibility.
