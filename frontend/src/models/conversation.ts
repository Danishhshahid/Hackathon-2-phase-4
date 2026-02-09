/** Conversation model for the conversational frontend */
import { z } from 'zod';
import { User } from './user';

// Conversation entity representing a single conversational thread with message history and user context
export interface Conversation {
  id: string;  // UUID: Primary key, unique identifier for the conversation
  user_id: string;  // Foreign key linking to the user who owns the conversation
  title?: string;  // Optional title for the conversation
  created_at: Date;  // Timestamp when the conversation was started
  updated_at: Date;  // Timestamp when the conversation was last updated
  message_count: number;  // Count of messages in the conversation
  metadata?: Record<string, any>;  // Additional data about the conversation context
}

// Request model for creating a new conversation
export interface ConversationCreate {
  user_id: string;  // Required user ID
  title?: string;  // Optional title for the conversation
  metadata?: Record<string, any>;  // Optional additional context
}

// Request model for updating a conversation
export interface ConversationUpdate {
  title?: string;  // Optional title update
  metadata?: Record<string, any>;  // Optional metadata update
}

// Response model for conversation info
export interface ConversationResponse {
  id: string;
  user_id: string;
  title?: string;
  created_at: Date;
  updated_at: Date;
  message_count: number;
  metadata?: Record<string, any>;
}

// Zod schema for validation
export const ConversationSchema = z.object({
  id: z.string().uuid(),
  user_id: z.string().uuid(),
  title: z.string().optional(),
  created_at: z.coerce.date(),
  updated_at: z.coerce.date(),
  message_count: z.number().int(),
  metadata: z.record(z.string(), z.any()).optional(),
});

export const ConversationCreateSchema = z.object({
  user_id: z.string().uuid(),
  title: z.string().max(255).optional(),
  metadata: z.record(z.string(), z.any()).optional(),
});

export const ConversationUpdateSchema = z.object({
  title: z.string().max(255).optional(),
  metadata: z.record(z.string(), z.any()).optional(),
});