/** ConversationHistory component for displaying conversation list */
import React from 'react';
import { Conversation } from '../../models/conversation';

interface ConversationHistoryProps {
  conversations: Conversation[];
  onSelectConversation: (conversationId: string) => void;
  loading?: boolean;
}

export const ConversationHistory: React.FC<ConversationHistoryProps> = ({
  conversations,
  onSelectConversation,
  loading = false
}) => {
  if (loading) {
    return (
      <div className="p-4">
        <p>Loading conversations...</p>
      </div>
    );
  }

  if (conversations.length === 0) {
    return (
      <div className="p-4 text-center text-gray-500">
        <p>No conversations yet</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <h3 className="font-medium text-gray-700 p-2">Recent Conversations</h3>
      <ul className="space-y-1 max-h-96 overflow-y-auto">
        {conversations.map((conversation) => (
          <li key={conversation.id}>
            <button
              onClick={() => onSelectConversation(conversation.id)}
              className="w-full text-left p-2 rounded hover:bg-gray-100 truncate"
              title={conversation.title || `Conversation ${conversation.id}`}
            >
              <div className="font-medium truncate">
                {conversation.title || 'Untitled Conversation'}
              </div>
              <div className="text-xs text-gray-500">
                {conversation.updated_at.toLocaleDateString()}
              </div>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ConversationHistory;