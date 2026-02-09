/** Chat-related type definitions for the conversational frontend */

// Define the role of the message sender
export enum MessageRole {
  USER = 'user',
  ASSISTANT = 'assistant',
  SYSTEM = 'system'
}

// Define the message interface
export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  metadata?: Record<string, any>;
}

// Define the chat request interface
export interface ChatRequest {
  conversation_id?: string;
  message: string;
  model?: string;
  stream?: boolean;
  metadata?: Record<string, any>;
}

// Define the chat response interface
export interface ChatResponse {
  conversation_id: string;
  message: ChatMessage;
  timestamp: Date;
  metadata?: Record<string, any>;
}

// Define the chat session interface
export interface ChatSession {
  id: string;
  title: string;
  created_at: Date;
  updated_at: Date;
  user_id: string;
  message_count: number;
}

// Define the chat configuration interface
export interface ChatConfig {
  model: string;
  temperature: number;
  max_tokens: number;
  stream: boolean;
}

// Define the emoji support interface
export interface EmojiSupport {
  enabled: boolean;
  supportedEmojis: string[];
  categoryFilter?: string[];
}