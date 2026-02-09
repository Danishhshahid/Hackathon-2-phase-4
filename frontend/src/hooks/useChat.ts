/** Chat hook for the conversational frontend */
import { useState, useEffect, useCallback, useRef } from 'react';
import { ChatMessage, MessageRole, ChatRequest, ChatResponse } from '../types/chat';
import { chatService } from '../services/chatService';
import { logger } from '../lib/logger';
import { useAuth } from './useAuth';

// Define the chat hook return type
interface UseChatReturn {
  messages: ChatMessage[];
  loading: boolean;
  error: string | null;
  sendMessage: (message: string) => Promise<void>;
  clearMessages: () => void;
  startNewConversation: () => Promise<void>;
  currentConversationId: string | null;
}

/**
 * Custom hook for managing chat interactions
 * @param conversationId Optional conversation ID to join an existing conversation
 * @returns Chat state and methods for interacting with the chat service
 */
export const useChat = (conversationId?: string): UseChatReturn => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(conversationId || null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const { state: authState } = useAuth();

  // Load conversation history if conversation ID is provided
  useEffect(() => {
    if (conversationId) {
      loadConversationHistory(conversationId);
    }
  }, [conversationId]);

  /**
   * Load conversation history from the backend
   * @param convId The conversation ID to load
   */
  const loadConversationHistory = async (convId: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      const conversationMessages = await chatService.getConversationMessages(convId);

      // Transform backend response to ChatMessage format
      const chatMessages: ChatMessage[] = conversationMessages.map((msg: any) => ({
        id: msg.id,
        conversation_id: msg.conversation_id,
        role: msg.role as MessageRole,
        content: msg.content,
        timestamp: new Date(msg.timestamp),
        metadata: msg.metadata ?? msg.metadata_ ?? {}
      }));

      setMessages(chatMessages);
      setCurrentConversationId(convId);
    } catch (err) {
      logger.error('Failed to load conversation history', { error: err });
      setError('Failed to load conversation history');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Send a message to the chat service
   * @param messageText The message text to send
   */
  const sendMessage = useCallback(async (messageText: string): Promise<void> => {
    if (loading) return;

    try {
      // Cancel any ongoing request
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }

      // Create new AbortController for this request
      abortControllerRef.current = new AbortController();

      setLoading(true);
      setError(null);

      // Add user message to UI immediately
      const userMessage: ChatMessage = {
        id: `temp-${Date.now()}`,
        conversation_id: currentConversationId || '',
        role: MessageRole.USER,
        content: messageText,
        timestamp: new Date(),
        metadata: {}
      };

      setMessages(prev => [...prev, userMessage]);

      // Call the backend service to process the message
      const response = await chatService.sendChatMessage(
        messageText,
        currentConversationId || undefined,
        {}
      );

      // Update conversation ID if this was a new conversation
      if (!currentConversationId && response.conversation_id) {
        setCurrentConversationId(response.conversation_id);
      }

      // Add AI response to messages
      const assistantMessage: ChatMessage = {
        id: response.message_id,
        conversation_id: response.conversation_id,
        role: MessageRole.ASSISTANT,
        content: response.response.content,
        timestamp: new Date(response.response.timestamp),
        metadata: {}
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      logger.error('Failed to send message', { error: err });
      setError('Failed to send message');

      // Remove the temporary user message if there was an error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setLoading(false);
      abortControllerRef.current = null;
    }
  }, [currentConversationId, loading]);

  /**
   * Clear all messages from the current conversation
   */
  const clearMessages = useCallback((): void => {
    setMessages([]);
    setError(null);
  }, []);

  /**
   * Start a new conversation
   */
  const startNewConversation = useCallback(async (): Promise<void> => {
    if (!authState.user?.id) {
      setError('User not authenticated');
      logger.error('Cannot create conversation: User not authenticated');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      // Create a new conversation
      const newConversation = await chatService.createConversation({
        user_id: authState.user.id,
        title: `Conversation ${new Date().toLocaleString()}`,
        metadata: { created_via: 'frontend' }
      });

      setCurrentConversationId(newConversation.id);
      setMessages([]);
    } catch (err) {
      logger.error('Failed to start new conversation', { error: err });
      setError('Failed to start new conversation');
    } finally {
      setLoading(false);
    }
  }, [authState.user]);

  return {
    messages,
    loading,
    error,
    sendMessage,
    clearMessages,
    startNewConversation,
    currentConversationId
  };
};
