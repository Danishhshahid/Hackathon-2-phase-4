/** ChatWindow component for the MCP Server and Task Tools chat interface */
import React, { useState, useEffect, useRef } from 'react';
import { Message } from './Message';
import { InputArea } from './InputArea';
import { ConversationHistory } from './ConversationHistory';
import { Conversation } from '../../models/conversation';
import { Message as MessageModel, MessageRole } from '../../models/message';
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
          user_id: authState.user.id,
          title: content.substring(0, 50) + (content.length > 50 ? '...' : ''),
        });

        if (onConversationCreated) {
          onConversationCreated(newConversation);
        }

        currentConversationId = newConversation.id;
        setConversationId(currentConversationId);
      }

      // Add user message to UI immediately
      const userMessage: MessageModel = {
        id: '', // Will be filled by backend
        conversation_id: currentConversationId,
        role: MessageRole.USER,
        content: content,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, userMessage]);

      // Send the message to the backend
      const response = await chatService.createMessage({
        conversation_id: currentConversationId,
        role: MessageRole.USER,
        content: content,
      });

      // Add AI response to messages
      if (response) {
        setMessages(prev => {
          // Replace temporary user message if needed, or just add response
          // Here we just add response assuming user message is already there
          // But actually we need to update the user message ID coming back?
          // For now just appending the response
          return [...prev, response];
        });
        if (onMessageSent) {
          onMessageSent(response);
        }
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
    <div className="flex flex-col h-full bg-gray-900/40 backdrop-blur-xl border border-white/10 rounded-2xl shadow-2xl overflow-hidden">
      {/* Chat header */}
      <div className="border-b border-white/10 px-6 py-4 bg-white/5 backdrop-blur-md">
        <h2 className="text-xl font-bold text-white tracking-wide bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
          {conversationId ? 'Conversation' : 'New Chat'}
        </h2>
        {error && (
          <div className="mt-2 text-sm text-red-400 bg-red-900/20 px-3 py-1 rounded-md border border-red-500/30">
            Error: {error}
          </div>
        )}
      </div>

      {/* Messages container */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent">
        {messages.map((message) => (
          <Message
            key={message.id || `temp-${Math.random()}`}
            message={message}
            isOwn={message.role === MessageRole.USER}
          />
        ))}
        {isLoading && (
          <div className="flex items-center space-x-3 text-blue-300/80 px-4">
            <div className="relative w-4 h-4">
              <div className="absolute inset-0 border-2 border-blue-400 border-t-transparent rounded-full animate-spin"></div>
            </div>
            <span className="text-sm font-medium tracking-wide animate-pulse">AI is thinking...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-white/10 p-4 bg-white/5 backdrop-blur-md">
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