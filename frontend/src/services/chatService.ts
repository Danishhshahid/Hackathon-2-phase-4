/** Chat service for the conversational frontend */
import { MessageCreate, MessageResponse, ConversationCreate, ConversationResponse } from '../models';
import ApiService from './api';
import { config } from '../config';

// Define the interface for the chat service
interface ChatServiceInterface {
  createMessage: (messageData: MessageCreate) => Promise<MessageResponse>;
  getConversationMessages: (conversationId: string) => Promise<MessageResponse[]>;
  createConversation: (conversationData: ConversationCreate) => Promise<ConversationResponse>;
  getConversations: () => Promise<ConversationResponse[]>;
  updateConversation: (conversationId: string, updateData: Partial<ConversationCreate>) => Promise<ConversationResponse>;
  deleteConversation: (conversationId: string) => Promise<boolean>;
  sendChatMessageStream: (
    message: string,
    conversationId?: string,
    onChunk?: (chunk: string) => void,
    metadata?: Record<string, any>
  ) => Promise<void>;
}

// Chat service class
export class ChatService extends ApiService implements ChatServiceInterface {
  constructor() {
    super(config.API_BASE_URL);
  }

  /**
   * Creates a new message in a conversation
   * @param messageData Data for the message to create
   * @returns Promise resolving to the created message
   */
  async createMessage(messageData: MessageCreate): Promise<MessageResponse> {
    try {
      const result = await this.sendChatMessage(
        messageData.content,
        messageData.conversation_id,
        messageData.metadata || {}
      );

      return {
        id: result.message_id,
        conversation_id: result.conversation_id,
        role: 'assistant',
        content: result.response.content,
        timestamp: new Date(result.response.timestamp),
        metadata: {},
      } as MessageResponse;
    } catch (error) {
      console.error('Error creating message:', error);
      throw error;
    }
  }

  /**
   * Gets all messages for a specific conversation
   * @param conversationId The ID of the conversation
   * @returns Promise resolving to an array of messages
   */
  async getConversationMessages(conversationId: string): Promise<MessageResponse[]> {
    try {
      const response = await this.get<MessageResponse[]>(`/api/conversations/${conversationId}/messages`);
      const data = (response.data.data || []) as any[];
      return data.map((msg) => ({
        ...msg,
        timestamp: new Date(msg.timestamp),
        metadata: msg.metadata ?? msg.metadata_ ?? undefined,
      })) as MessageResponse[];
    } catch (error) {
      console.error('Error getting conversation messages:', error);
      throw error;
    }
  }

  /**
   * Creates a new conversation
   * @param conversationData Data for the conversation to create
   * @returns Promise resolving to the created conversation
   */
  async createConversation(conversationData: ConversationCreate): Promise<ConversationResponse> {
    try {
      const response = await this.post<ConversationResponse>('/api/conversations', conversationData);
      const data = response.data.data as any;

      if (!data) {
        throw new Error('Failed to create conversation');
      }

      return {
        ...data,
        created_at: new Date(data.created_at),
        updated_at: new Date(data.updated_at),
        metadata: data.metadata ?? data.metadata_ ?? undefined,
      } as ConversationResponse;
    } catch (error) {
      console.error('Error creating conversation:', error);
      throw error;
    }
  }

  /**
   * Gets all conversations for the current user
   * @returns Promise resolving to an array of conversations
   */
  async getConversations(): Promise<ConversationResponse[]> {
    try {
      const response = await this.get<ConversationResponse[]>('/api/conversations');
      const data = (response.data.data || []) as any[];
      return data.map((conv) => ({
        ...conv,
        created_at: new Date(conv.created_at),
        updated_at: new Date(conv.updated_at),
        metadata: conv.metadata ?? conv.metadata_ ?? undefined,
      })) as ConversationResponse[];
    } catch (error) {
      console.error('Error getting conversations:', error);
      throw error;
    }
  }

  /**
   * Updates an existing conversation
   * @param conversationId The ID of the conversation to update
   * @param updateData Data to update in the conversation
   * @returns Promise resolving to the updated conversation
   */
  async updateConversation(conversationId: string, updateData: Partial<ConversationCreate>): Promise<ConversationResponse> {
    try {
      const response = await this.put<ConversationResponse>(`/api/conversations/${conversationId}`, updateData);
      const data = response.data.data as any;

      if (!data) {
        throw new Error('Failed to update conversation');
      }

      return {
        ...data,
        created_at: new Date(data.created_at),
        updated_at: new Date(data.updated_at),
        metadata: data.metadata ?? data.metadata_ ?? undefined,
      } as ConversationResponse;
    } catch (error) {
      console.error('Error updating conversation:', error);
      throw error;
    }
  }

  /**
   * Deletes a conversation
   * @param conversationId The ID of the conversation to delete
   * @returns Promise resolving to a boolean indicating success
   */
  async deleteConversation(conversationId: string): Promise<boolean> {
    try {
      await this.delete<void>(`/api/conversations/${conversationId}`);
      return true;
    } catch (error) {
      console.error('Error deleting conversation:', error);
      throw error;
    }
  }

  /**
   * Sends a chat message to the AI agent
   * @param message The message text to send
   * @param conversationId Optional conversation ID for existing conversations
   * @param metadata Optional metadata for the message
   * @returns Promise resolving to the chat response
   */
  async sendChatMessage(
    message: string,
    conversationId?: string,
    metadata?: Record<string, any>
  ): Promise<any> {
    try {
      const payload = {
        message,
        conversation_id: conversationId || null,
        metadata: metadata || null
      };

      const response = await this.post('/api/chat', payload);
      return response.data.data ?? response.data;
    } catch (error) {
      console.error('Error sending chat message:', error);
      throw error;
    }
  }

  /**
   * Sends a chat message and returns a stream of responses
   * @param message The message text to send
   * @param conversationId Optional conversation ID
   * @param onChunk Callback for each chunk of the message
   * @param metadata Optional metadata
   */
  async sendChatMessageStream(
    message: string,
    conversationId?: string,
    onChunk?: (chunk: string) => void,
    metadata?: Record<string, any>
  ): Promise<void> {
    try {
      const payload = {
        message,
        conversation_id: conversationId || null,
        metadata: metadata || null
      };

      const response = await fetch(`${config.API_BASE_URL}/api/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('jwt_token')}` // Pass auth token
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error(`Streaming request failed: ${response.statusText}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('Response body is not readable');
      }

      const decoder = new TextDecoder();
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') break;

            try {
              const parsed = JSON.parse(data);
              if (parsed.content && onChunk) {
                onChunk(parsed.content);
              }
            } catch (e) {
              console.error('Error parsing stream chunk:', e);
            }
          }
        }
      }
    } catch (error) {
      console.error('Error in sendChatMessageStream:', error);
      throw error;
    }
  }
}

// Create and export a singleton instance of the chat service
export const chatService = new ChatService();

// Export the interface and types
export type { ChatServiceInterface };
