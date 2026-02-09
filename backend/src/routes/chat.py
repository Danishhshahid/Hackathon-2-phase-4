"""Chat routes."""
from typing import Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from pydantic import BaseModel
import re

from ..database import get_session
from ..models.user import User
from ..models.chat import Conversation, ConversationCreate, Message, MessageRole
from ..services.agent_service import AgentService, AgentServiceError
from ..services.conversation_service import ConversationService
from ..services.task_service import TaskService
from ..models.task import TaskCreate
from ..config import config
import logging
from ..api.deps import get_current_user

router = APIRouter()
agent_service = AgentService()
conversation_service = ConversationService()
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[UUID] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatResponseData(BaseModel):
    conversation_id: UUID
    response: Dict[str, Any]  # Contains content, timestamp, role
    message_id: UUID
    status: str


class ChatResponse(BaseModel):
    success: bool
    data: ChatResponseData


class ErrorResponse(BaseModel):
    success: bool
    error: Dict[str, Any]


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a message to the chat agent",
    description="Main endpoint for sending messages to the AI agent and receiving responses"
)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """Handle chat conversation with stateless architecture.

    The system follows a stateless request cycle:
    1. Authenticate user
    2. Fetch full conversation history from database
    3. Process with OpenAI Agent SDK
    4. Store user message and agent response to database
    5. Return agent response
    """
    user_id = current_user.id

    # Validate request
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )

    if len(request.message) > 10000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message exceeds maximum length of 10000 characters"
        )

    conversation_id = request.conversation_id

    # Get or create conversation
    if conversation_id is None:
        # Create new conversation
        conversation = await conversation_service.create_conversation(
            session, 
            user_id, 
            ConversationCreate(
                user_id=user_id, 
                title=f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )
        )
        conversation_id = conversation.id
    else:
        # Verify user owns the conversation
        existing_conversation = await conversation_service.get_conversation(
            session, conversation_id, user_id
        )
        if not existing_conversation:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to the specified conversation"
            )

    try:
        # Fetch full conversation history from database (stateless approach)
        conversation_history = await conversation_service.get_conversation_messages(
            session, conversation_id, user_id
        )

        # Task intent handling (improved natural language processing)
        raw_message = request.message.strip()
        normalized = raw_message.lower()
        ai_response = None

        def _extract_task_title(text: str) -> Optional[str]:
            """Extract task title from natural language input."""
            # Match quoted title first
            match = re.search(r'["""'']([^"""'']+)["""'']', text)
            if match:
                return match.group(1).strip()
            
            # Match after common patterns with colons/dashes
            match = re.search(r'(?:task|called|named):?\s+(.+)', text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
            
            # Fallback: remove common prefixes
            prefixes = [
                "add a new task",
                "add new task",
                "create a new task",
                "create new task",
                "add task",
                "create task",
                "new task",
                "add a task called",
                "create a task called",
                "add",
                "create",
            ]
            lowered = text.lower()
            for p in prefixes:
                if lowered.startswith(p):
                    title = text[len(p):].strip(" :.-")
                    # Remove "called" or "named" if present
                    title = re.sub(r'^(called|named)\s+', '', title, flags=re.IGNORECASE)
                    return title
            return None

        # Task creation patterns
        if any(kw in normalized for kw in ["add task", "add a task", "add a new task", "create task", "new task", "create a task"]):
            title = _extract_task_title(raw_message)
            if not title:
                ai_response = "Of course! What would you like to name this task? 😊"
            else:
                task = await TaskService.create_task(
                    session,
                    str(user_id),
                    TaskCreate(title=title)
                )
                ai_response = f"Great! I've added \"{task.title}\" to your list. You're all set! 🎉"

        # Task listing patterns
        elif any(kw in normalized for kw in ["list tasks", "show tasks", "show my tasks", "what tasks", "my tasks", "tasks i have"]):
            tasks = await TaskService.list_tasks(session, str(user_id))
            if not tasks:
                ai_response = "You don't have any tasks yet! Would you like to create one to get started? 📝"
            else:
                top = "\\n".join([f"• {t.title} {'✅' if t.is_completed else '⏳'}" for t in tasks[:10]])
                more = f"\\n...and {len(tasks) - 10} more" if len(tasks) > 10 else ""
                ai_response = f"Here are your tasks! 📋\\n{top}{more}"

        # Task stats patterns
        elif any(kw in normalized for kw in ["stats", "statistics", "progress", "summary", "how many tasks"]):
            tasks = await TaskService.list_tasks(session, str(user_id))
            total = len(tasks)
            completed = len([t for t in tasks if t.is_completed])
            pending = total - completed
            ai_response = f"Looking good! 📊 You have {total} tasks total: {completed} done and {pending} still pending. Keep it up!"


        # Bulk task completion patterns (must be before individual completion)
        if any(kw in normalized for kw in ["mark all", "complete all", "all tasks", "mark everything", "complete everything"]):
            # Check if this is a completion request
            if any(kw in normalized for kw in ["complete", "done", "as done", "as complete", "finished"]):
                tasks = await TaskService.list_tasks(session, str(user_id))
                pending_tasks = [t for t in tasks if not t.is_completed]
                
                if not pending_tasks:
                    ai_response = "Looks like all your tasks are already completed! Great work! 🌟"
                else:
                    # Mark all pending tasks as complete
                    completed_count = 0
                    for task in pending_tasks:
                        await TaskService.toggle_completion(session, task.id, str(user_id))
                        completed_count += 1
                    
                    ai_response = f"Awesome! 🎊 I've marked all {completed_count} pending tasks as complete. You're crushing it today!"
        
        # Task completion patterns (individual tasks)
        elif any(kw in normalized for kw in ["complete", "mark complete", "mark as done", "mark as complete", "finish task", "done"]):
            # Extract the task identifier (could be UUID or title)
            # Try to find: "mark X as complete", "complete X", etc.
            patterns = [
                r'(?:mark|complete|finish)\s+(.+?)(?:\s+as\s+(?:complete|done))?$',
                r'(?:mark|complete|finish)\s+task\s+(.+?)(?:\s+as\s+(?:complete|done))?$',
            ]
            
            task_identifier = None
            for pattern in patterns:
                match = re.search(pattern, normalized, re.IGNORECASE)
                if match:
                    task_identifier = match.group(1).strip()
                    break
            
            if not task_identifier:
                # Fallback: try last word/phrase
                task_identifier = raw_message.split(maxsplit=2)[-1] if len(raw_message.split()) > 1 else None
            
            if task_identifier:
                # Try UUID first
                try:
                    task_id = UUID(task_identifier)
                    task = await TaskService.toggle_completion(session, task_id, str(user_id))
                    if task:
                        ai_response = f"✅ Marked \"{task.title}\" as {'done' if task.is_completed else 'pending'}"
                    else:
                        ai_response = "Couldn't find that task."
                except ValueError:
                    # Not a UUID, try to find by title
                    tasks = await TaskService.list_tasks(session, str(user_id))
                    # Case-insensitive partial match
                    matching_tasks = [t for t in tasks if task_identifier.lower() in t.title.lower()]
                    
                    if len(matching_tasks) == 1:
                        task = await TaskService.toggle_completion(session, matching_tasks[0].id, str(user_id))
                        ai_response = f"✅ Marked \"{task.title}\" as {'done' if task.is_completed else 'pending'}"
                    elif len(matching_tasks) > 1:
                        titles = ", ".join([f'"{t.title}"' for t in matching_tasks[:3]])
                        ai_response = f"Found multiple tasks: {titles}. Be more specific?"
                    else:
                        ai_response = f"Couldn't find a task matching \"{task_identifier}\"."
            else:
                ai_response = "Which task should I mark as complete?"

        # Task deletion patterns
        elif any(kw in normalized for kw in ["delete", "remove task", "remove a task"]):
            # Extract the task identifier
            patterns = [
                r'(?:delete|remove)\s+(.+?)(?:\s+task)?$',
                r'(?:delete|remove)\s+task\s+(.+)$',
            ]
            
            task_identifier = None
            for pattern in patterns:
                match = re.search(pattern, normalized, re.IGNORECASE)
                if match:
                    task_identifier = match.group(1).strip()
                    break
            
            if not task_identifier:
                task_identifier = raw_message.split(maxsplit=1)[-1] if len(raw_message.split()) > 1 else None
            
            if task_identifier:
                # Try UUID first
                try:
                    task_id = UUID(task_identifier)
                    deleted = await TaskService.delete_task(session, task_id, str(user_id))
                    ai_response = "🗑️ Deleted!" if deleted else "Couldn't find that task."
                except ValueError:
                    # Not a UUID, try to find by title
                    tasks = await TaskService.list_tasks(session, str(user_id))
                    matching_tasks = [t for t in tasks if task_identifier.lower() in t.title.lower()]
                    
                    if len(matching_tasks) == 1:
                        deleted = await TaskService.delete_task(session, matching_tasks[0].id, str(user_id))
                        ai_response = f"🗑️ Deleted \"{matching_tasks[0].title}\"!"
                    elif len(matching_tasks) > 1:
                        titles = ", ".join([f'"{t.title}"' for t in matching_tasks[:3]])
                        ai_response = f"Found multiple tasks: {titles}. Which one?"
                    else:
                        ai_response = f"Couldn't find a task matching \"{task_identifier}\"."
            else:
                ai_response = "Which task should I delete?"


        # If no local task intent matched, fall back to the AI response
        if ai_response is None:
            ai_response = await agent_service.generate_response(
                conversation_history=conversation_history,
                user_message=request.message,
                user_id=user_id,
                session=session
            )


        # Save user message to database
        user_message = await conversation_service.create_message(
            session,
            conversation_id,
            user_id,
            MessageRole.USER,
            request.message,
            request.metadata
        )

        # Save AI response to database
        ai_message = await conversation_service.create_message(
            session,
            conversation_id,
            user_id,
            MessageRole.ASSISTANT,
            ai_response,
            request.metadata
        )

        # Update conversation timestamp
        await conversation_service.update_conversation_timestamp(session, conversation_id)

        # Prepare response in the required format
        response_data = ChatResponseData(
            conversation_id=conversation_id,
            response={
                "content": ai_response,
                "timestamp": ai_message.timestamp.isoformat(),
                "role": "assistant"
            },
            message_id=ai_message.id,
            status="completed"
        )

        return ChatResponse(success=True, data=response_data)

    except AgentServiceError as e:
        # Rollback user message if agent processing fails
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        await session.rollback()
        logger.exception("Chat handler failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}" if config.DEBUG else "Unexpected error"
        )


# The following endpoint is now handled by conversations.py, but keeping this for backward compatibility
@router.get(
    "/conversations",
    summary="Get user conversations (deprecated)",
    description="Use /api/v1/conversations instead"
)
async def get_conversations_deprecated(
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """Deprecated: Get all conversations for the current user."""
    user_id = UUID(current_user_id)
    statement = select(Conversation).where(
        Conversation.user_id == user_id
    ).order_by(Conversation.updated_at.desc())
    result = await session.exec(statement)
    return result.all()


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """Streaming chat endpoint using Server-Sent Events."""
    user_id = current_user.id
    conversation_id = request.conversation_id

    # Get conversation history
    conversation_history = await conversation_service.get_conversation_messages(
        session, conversation_id, user_id
    )

    async def event_generator():
        full_response = ""
        async for chunk in agent_service.generate_stream(
            conversation_history, request.message, user_id, session
        ):
            full_response += chunk
            yield f"data: {json.dumps({'content': chunk})}\n\n"
        
        # After stream finishes, indicate completion
        yield "data: [DONE]\n\n"

    from fastapi.responses import StreamingResponse
    return StreamingResponse(event_generator(), media_type="text/event-stream")

