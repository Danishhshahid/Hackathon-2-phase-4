# chat_functions.py - Helper functions for AI function calls
"""Helper functions to execute AI-requested task operations."""
import re
from typing import Optional, List, Dict, Any
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from ..services.task_service import TaskService
from ..schemas.task import TaskCreate


async def execute_create_task(
    session: AsyncSession,
    user_id: str,
    arguments: Dict[str, Any]
) -> str:
    """Execute create_task function call."""
    title = arguments.get("title", "").strip()
    description = arguments.get("description", "")
    
    if not title:
        return "I need a task title to create it. What should I name the task?"
    
    task = await TaskService.create_task(
        session,
        user_id,
        TaskCreate(title=title, description=description if description else None)
    )
    return f"Great! I've added \"{task.title}\" to your list. You're all set! 🎉"


async def execute_list_tasks(
    session: AsyncSession,
    user_id: str,
    arguments: Dict[str, Any]
) -> str:
    """Execute list_tasks function call."""
    filter_type = arguments.get("filter", "all")
    
    tasks = await TaskService.list_tasks(session, user_id)
    
    if filter_type == "completed":
        tasks = [t for t in tasks if t.is_completed]
    elif filter_type == "pending":
        tasks = [t for t in tasks if not t.is_completed]
    
    if not tasks:
        if filter_type == "completed":
            return "You don't have any completed tasks yet! Time to finish some work! 💪"
        elif filter_type == "pending":
            return "Awesome! You've completed everything! No pending tasks! 🌟"
        else:
            return "You don't have any tasks yet! Would you like to create one to get started? 📝"
    
    top = "\\n".join([f"• {t.title} {'✅' if t.is_completed else '⏳'}" for t in tasks[:10]])
    more = f"\\n...and {len(tasks) - 10} more" if len(tasks) > 10 else ""
    
    filter_text = f" ({filter_type})" if filter_type != "all" else ""
    return f"Here are your tasks{filter_text}! 📋\\n{top}{more}"


async def execute_complete_tasks(
    session: AsyncSession,
    user_id: str,
    arguments: Dict[str, Any]
) -> str:
    """Execute complete_tasks function call."""
    identifier = arguments.get("task_identifier", "").strip().lower()
    
    if not identifier:
        return "Which task should I mark as complete?"
    
    tasks = await TaskService.list_tasks(session, user_id)
    
    # Handle "all" case
    if identifier == "all" or identifier in ["everything", "all tasks", "all of them"]:
        pending_tasks = [t for t in tasks if not t.is_completed]
        
        if not pending_tasks:
            return "Looks like all your tasks are already completed! Great work! 🌟"
        
        completed_count = 0
        for task in pending_tasks:
            await TaskService.toggle_completion(session, task.id, user_id)
            completed_count += 1
        
        return f"Awesome! 🎊 I've marked all {completed_count} pending tasks as complete. You're crushing it today!"
    
    # Try to find by UUID first
    try:
        task_id = UUID(identifier)
        task = await TaskService.toggle_completion(session, task_id, user_id)
        if task:
            return f"Perfect! ✅ I've marked \"{task.title}\" as {'done' if task.is_completed else 'pending'}. Nice work!"
        else:
            return "Hmm, I couldn't find that task. Can you double-check the task ID?"
    except ValueError:
        pass
    
    # Find by title (case-insensitive partial match)
    matching_tasks = [t for t in tasks if identifier in t.title.lower()]
    
    if len(matching_tasks) == 1:
        task = await TaskService.toggle_completion(session, matching_tasks[0].id, user_id)
        return f"Perfect! ✅ I've marked \"{task.title}\" as {'done' if task.is_completed else 'pending'}. Great job!"
    elif len(matching_tasks) > 1:
        titles = ", ".join([f'"{t.title}"' for t in matching_tasks[:3]])
        return f"I found multiple tasks matching that: {titles}. Can you be more specific?"
    else:
        return f"I couldn't find a task matching \"{identifier}\". Want to try again with a different name?"


async def execute_delete_tasks(
    session: AsyncSession,
    user_id: str,
    arguments: Dict[str, Any]
) -> str:
    """Execute delete_tasks function call."""
    identifier = arguments.get("task_identifier", "").strip().lower()
    
    if not identifier:
        return "Which task should I delete?"
    
    tasks = await TaskService.list_tasks(session, user_id)
    
    # Handle "all" case
    if identifier == "all" or identifier in ["everything", "all tasks", "all of them", "all my tasks"]:
        if not tasks:
            return "You don't have any tasks to delete! 🤷"
        
        count = len(tasks)
        for task in tasks:
            await TaskService.delete_task(session, task.id, user_id)
        
        return f"All done! 🗑️ I've deleted all {count} tasks. Starting fresh!"
    
    # Try to find by UUID first
    try:
        task_id = UUID(identifier)
        task = await TaskService.get_task_by_id(session, task_id, user_id)
        if task:
            await TaskService.delete_task(session, task_id, user_id)
            return f"Deleted! 🗑️ \"{task.title}\" is gone."
        else:
            return "Hmm, I couldn't find that task. Can you double-check the task ID?"
    except ValueError:
        pass
    
    # Find by title (case-insensitive partial match)
    matching_tasks = [t for t in tasks if identifier in t.title.lower()]
    
    if len(matching_tasks) == 1:
        task = matching_tasks[0]
        await TaskService.delete_task(session, task.id, user_id)
        return f"Deleted! 🗑️ \"{task.title}\" is gone."
    elif len(matching_tasks) > 1:
        titles = ", ".join([f'"{t.title}"' for t in matching_tasks[:3]])
        return f"I found multiple tasks matching that: {titles}. Which one should I delete?"
    else:
        return f"I couldn't find a task matching \"{identifier}\". Want to try a different name?"
