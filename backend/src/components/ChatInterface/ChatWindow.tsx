/** ChatWindow component for the MCP Server and Task Tools chat interface */
import React, { useState, useEffect, useRef } from 'react';
import { Message } from './Message';
import { InputArea } from './InputArea';
import { ConversationHistory } from './ConversationHistory';
import { Message as MessageModel, Conversation } from '../../models/mcp_task';
import { useAuth } from '../../hooks/useAuth';
import { chatService } from '../../services/chatService';

interface ChatWindowProps {
  conversationId?: string;
  initialMessages?: MessageModel[];
  onMessageSent?: (message: MessageModel) => void;
  onConversationCreated?: (conversation: Conversation) => void;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
  conversationId: propConversationId,
  initialMessages = [],
  onMessageSent,
  onConversationCreated
}) => {
  const { state: authState } = useAuth();
  const [messages, setMessages] = useState<MessageModel[]>(initialMessages);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | undefined>(propConversationId);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Handle sending a new message
  const handleSendMessage = async (content: string) => {
    if (!authState.user?.id) {
      setError('User not authenticated');
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      // If we don't have a conversation ID yet, create a new conversation
      let currentConversationId = conversationId;
      if (!currentConversationId) {
        const newConversation = await chatService.createConversation({
          user_id: authState.user.id.toString(),
          title: content.substring(0, 50) + (content.length > 50 ? '...' : ''),
        });

        if (onConversationCreated) {
          onConversationCreated(newConversation);
        }

        currentConversationId = newConversation.id.toString();
        setConversationId(currentConversationId);
      }

      // Add user message to UI immediately
      const userMessage: MessageModel = {
        id: '', // Will be filled by backend
        conversation_id: currentConversationId,
        user_id: authState.user.id.toString(),
        role: 'user',
        content: content,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, userMessage]);

      // Send the message to the backend
      const response = await chatService.createMessage({
        conversation_id: currentConversationId,
        user_id: authState.user.id.toString(),
        role: 'user',
        content: content,
      });

      // Add AI response to messages
      if (response.success && response.data) {
        setMessages(prev => [...prev, response.data]);
        if (onMessageSent) {
          onMessageSent(response.data);
        }
      } else {
        throw new Error(response.error?.message || 'Failed to get response from AI');
      }
    } catch (err) {
      console.error('Error sending message:', err);
      setError(err instanceof Error ? err.message : 'An error occurred while sending the message');
      // Remove the user message from UI since the operation failed
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-white border border-gray-200 rounded-lg shadow-sm">
      {/* Chat header */}
      <div className="border-b border-gray-200 px-4 py-3">
        <h2 className="text-lg font-semibold text-gray-800">
          {conversationId ? 'Conversation' : 'New Chat'}
        </h2>
        {error && (
          <div className="mt-2 text-sm text-red-600">
            Error: {error}
          </div>
        )}
      </div>

      {/* Messages container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <Message
            key={message.id || `temp-${Math.random()}`}
            message={message}
            isOwn={message.user_id === authState.user?.id.toString()}
          />
        ))}
        {isLoading && (
          <div className="flex items-center space-x-2 text-gray-500">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
            <span>AI is thinking...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-gray-200 p-4">
        <InputArea
          onSendMessage={handleSendMessage}
          disabled={isLoading || !authState.isAuthenticated}
          placeholder="Type your message here..."
        />
      </div>
    </div>
  );
};

export default ChatWindow;