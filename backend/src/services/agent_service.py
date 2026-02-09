"""Agent service for interacting with OpenAI Agents SDK."""
import asyncio
import json
import logging
import os
from typing import List, Optional, Dict, Any, Union
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from datetime import datetime

from ..models.chat import Message, MessageRole
from ..models.user import User
from ..config import config


class AgentServiceError(Exception):
    """Custom exception for agent service errors."""
    pass


class AgentService:
    """Service for handling OpenAI Agent operations."""

    def __init__(self):
        """Initialize the agent service."""
        self.logger = logging.getLogger(__name__)

        # Function calling is disabled; local task intents are handled in chat routes.


        # Initialize OpenAI client with proper environment configuration
        try:
            from openai import AsyncOpenAI
            
            # Force OpenRouter (no OpenAI usage)
            openrouter_api_key = config.OPENROUTER_API_KEY
            if not openrouter_api_key:
                raise AgentServiceError("OPENROUTER_API_KEY is required (OpenAI is disabled)")

            self.logger.info("Initializing AgentService with OpenRouter")
            self.client = AsyncOpenAI(
                api_key=openrouter_api_key,
                base_url="https://openrouter.ai/api/v1",
                default_headers={
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "MCP Chat Application"
                }
            )
            # Default to a free OpenRouter model unless overridden
            self.model = os.getenv("OPENROUTER_MODEL", "mistralai/mistral-7b-instruct")

        except ImportError:
            raise AgentServiceError("OpenAI library not installed. Please install it with 'pip install openai'")
        except Exception as e:
            raise AgentServiceError(f"Failed to initialize OpenAI client: {str(e)}")

    def _format_conversation_history(self, conversation_history: List[Message]) -> List[dict]:
        """Convert conversation history to format expected by OpenAI."""
        formatted_history = []
        for message in conversation_history:
            role = "user" if message.role == MessageRole.USER else "assistant"
            formatted_history.append({
                "role": role,
                "content": message.content
            })
        return formatted_history

    async def generate_response(
        self,
        conversation_history: List[Message],
        user_message: str,
        user_id: UUID,
        session: AsyncSession
    ) -> Union[str, Dict[str, Any]]:
        """Generate response from the agent based on conversation history."""
        try:
            # Validate inputs before sending to agent
            await self.validate_agent_inputs(conversation_history, user_message)

            # Format the conversation history for the agent
            formatted_history = self._format_conversation_history(conversation_history)

            # Add system prompt to guide AI behavior
            system_prompt = {
                "role": "system",
                "content": (
                    "You are a friendly and helpful task management assistant. "
                    "Be warm, conversational, and supportive in your responses. "
                    "Use 2-3 sentences and maintain a friendly tone like you're talking to a colleague. "
                    "When helping with tasks, be encouraging and clear. "
                    "Feel free to use appropriate emojis to add personality. "
                    "If you don't understand something, ask friendly follow-up questions."
                )
            }

            # Prepare messages for the API call - include system prompt, history, and new user message
            messages = [system_prompt] + formatted_history + [{"role": "user", "content": user_message}]

            # Call the OpenAI API to get agent response
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=400  # Increased for conversational responses
            )

            # Extract the response
            message = response.choices[0].message
            
            # Otherwise, return the text response
            agent_response = message.content

            if not agent_response:
                raise AgentServiceError("Agent returned an empty response")

            self.logger.info(f"Generated agent response with {len(agent_response)} characters")
            return agent_response

        except asyncio.TimeoutError:
            self.logger.error("Timeout occurred while waiting for agent response")
            raise AgentServiceError("Timeout occurred while waiting for agent response")
        except Exception as e:
            self.logger.error(f"Error in agent service: {str(e)}")
            raise AgentServiceError(f"Failed to generate agent response: {str(e)}")

    async def process_agent_tools(self, tools_output: dict, session: AsyncSession) -> str:
        """Process outputs from agent tools if needed."""
        # In a real implementation, this would process any tools called by the agent
        # For now, we'll just return a placeholder
        return "Processed tools successfully"

    async def validate_agent_inputs(self, conversation_history: List[Message], user_message: str) -> bool:
        """Validate inputs before sending to agent."""
        if not user_message or not user_message.strip():
            raise AgentServiceError("User message cannot be empty")

        if len(user_message) > 10000:  # From our API contract
            raise AgentServiceError("User message exceeds maximum length of 10000 characters")

        # Check that conversation history is reasonable (not too long for context window)
        total_chars = sum(len(msg.content) for msg in conversation_history) + len(user_message)
        if total_chars > 50000:  # Rough estimate for context window
            raise AgentServiceError("Conversation context too long, please start a new conversation")

        return True

    async def generate_stream(
        self,
        conversation_history: List[Message],
        user_message: str,
        user_id: UUID,
        session: AsyncSession
    ):
        """Generate streaming response from the agent."""
        try:
            # Validate inputs
            await self.validate_agent_inputs(conversation_history, user_message)

            # Format history
            formatted_history = self._format_conversation_history(conversation_history)

            # System prompt
            system_prompt = {
                "role": "system",
                "content": (
                    "You are a friendly and helpful task management assistant. "
                    "Be warm, conversational, and supportive. Use 2-3 sentences. "
                    "Maintain a friendly tone and use emojis appropriately."
                )
            }

            messages = [system_prompt] + formatted_history + [{"role": "user", "content": user_message}]

            # Call OpenAI with streaming (Note: streaming might not support tools as easily in a single pass)
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=0.7,
                max_tokens=500
            )

            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            self.logger.error(f"Error in streaming: {str(e)}")
            yield f"Error: {str(e)}"

    def handle_error_scenario(self, error_type: str) -> str:
        """Handle specific error scenarios that might occur during agent processing."""
        error_responses = {
            "api_timeout": "The agent service is currently experiencing high load. Please try again.",
            "invalid_request": "There was an issue with your request. Please try again.",
            "quota_exceeded": "The agent service quota has been reached. Please try again later.",
            "authentication_failed": "There was an issue authenticating with the agent service. Please try again.",
            "content_policy_violation": "Your message contained content that couldn't be processed. Please revise your message."
        }

        return error_responses.get(error_type, "An error occurred while processing your request. Please try again.")
