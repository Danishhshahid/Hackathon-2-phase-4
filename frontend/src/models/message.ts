/** Message model for the conversational frontend */
import { z } from 'zod';
import { Conversation } from './conversation';

// Enum for message roles
export enum MessageRole {
  USER = 'user',
  ASSISTANT = 'assistant',
}

// Message entity representing an individual message within a conversation, either from user or AI assistant
export interface Message {
  id: string;  // UUID: Primary key, unique identifier for the message
  conversation_id: string;  // Foreign key linking to the conversation
  role: MessageRole;  // Role: indicates if message is from user or assistant
  content: string;  // Text content of the message
  timestamp: Date;  // When the message was created
  metadata?: Record<string, any>;  // Additional data like token counts, processing status
}

// Request model for creating a new message
export interface MessageCreate {
  conversation_id: string;  // Required conversation ID
  role: MessageRole;  // Required role
  content: string;  // Required content
  metadata?: Record<string, any>;  // Optional additional data
}

// Request model for updating a message
export interface MessageUpdate {
  content?: string;  // Optional content update
  metadata?: Record<string, any>;  // Optional metadata update
}

// Response model for message info
export interface MessageResponse {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  metadata?: Record<string, any>;
}

// Zod schema for validation
export const MessageSchema = z.object({
  id: z.string().uuid(),
  conversation_id: z.string().uuid(),
  role: z.nativeEnum(MessageRole),
  content: z.string(),
  timestamp: z.coerce.date(),
  metadata: z.record(z.string(), z.any()).optional(),
});

export const MessageCreateSchema = z.object({
  conversation_id: z.string().uuid(),
  role: z.nativeEnum(MessageRole),
  content: z.string().min(1).max(10000),  // Limit content to reasonable length
  metadata: z.record(z.string(), z.any()).optional(),
});

export const MessageUpdateSchema = z.object({
  content: z.string().min(1).max(10000).optional(),
  metadata: z.record(z.string(), z.any()).optional(),
});