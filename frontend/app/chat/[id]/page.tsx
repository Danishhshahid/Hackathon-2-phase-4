'use client';

/** Dynamic chat page for specific conversation in App Router */
import React, { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ChatWindow } from '@/src/components/ChatInterface/ChatWindow';
import { ConversationHistory } from '@/src/components/ChatInterface/ConversationHistory';
import { Conversation } from '@/src/models/conversation';
import { useAuth } from '@/src/hooks/useAuth';
import { chatService } from '@/src/services/chatService';
import { ProtectedRouteClient } from '@/components/ProtectedRouteClient';

const ChatPageContent: React.FC = () => {
  const router = useRouter();
  const params = useParams(); // This will contain the id from the route
  const conversationId = params.id as string;
  const { state: authState } = useAuth();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<string | null>(conversationId || null);
  const [loadingConversations, setLoadingConversations] = useState(true);

  // Load conversations on component mount
  useEffect(() => {
    const loadConversations = async () => {
      if (!authState.user?.id) {
        return;
      }

      try {
        setLoadingConversations(true);
        const userConversations = await chatService.getConversations();
        setConversations(userConversations);
      } catch (error) {
        console.error('Error loading conversations:', error);
      } finally {
        setLoadingConversations(false);
      }
    };

    loadConversations();
  }, [authState.user?.id]);

  // Handle selecting a conversation
  const handleSelectConversation = (conversationId: string) => {
    setSelectedConversationId(conversationId);
    router.push(`/chat/${conversationId}`);
  };

  // Handle creating a new conversation
  const handleCreateNewConversation = async () => {
    setSelectedConversationId(null);
    router.push('/chat');
  };

  // Handle message sent event
  const handleMessageSent = (message: any) => {
    // Update conversation list if needed
    console.log('Message sent:', message);
  };

  // Handle conversation created event
  const handleConversationCreated = (conversation: Conversation) => {
    setConversations(prev => [conversation, ...prev]);
    setSelectedConversationId(conversation.id);
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar for conversation history */}
      <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-4">
          <h1 className="text-xl font-bold text-gray-800">Task Assistant</h1>
          <button
            onClick={handleCreateNewConversation}
            className="mt-4 w-full bg-blue-500 hover:bg-blue-600 text-white py-2 px-4 rounded-lg transition"
          >
            + New Conversation
          </button>
        </div>
        <div className="flex-1 overflow-y-auto">
          <ConversationHistory
            conversations={conversations}
            onSelectConversation={handleSelectConversation}
            loading={loadingConversations}
          />
        </div>
      </div>

      {/* Main chat area */}
      <div className="flex-1 flex flex-col">
        <ChatWindow
          conversationId={selectedConversationId || undefined}
          onMessageSent={handleMessageSent}
          onConversationCreated={handleConversationCreated}
        />
      </div>
    </div>
  );
};

const SpecificChatPage: React.FC = () => {
  return (
    <ProtectedRouteClient>
      <ChatPageContent />
    </ProtectedRouteClient>
  );
};

export default SpecificChatPage;