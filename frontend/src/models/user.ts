/** User model for the conversational frontend */
import { z } from 'zod';

// User entity representing an authenticated user of the system
export interface User {
  id: string;  // UUID/Integer: Primary key, unique identifier for the user
  name?: string;
  email: string;  // User's email address, unique constraint
  created_at: Date;  // Timestamp when the user account was created
  updated_at: Date;  // Timestamp when the user account was last updated
  is_active: boolean;  // Flag indicating if the user account is active
}

// Request model for creating a new user
export interface UserCreate {
  name?: string;
  email: string;  // Email must be non-empty string
  password?: string;
  is_active?: boolean;  // Optional flag, defaults to true
}

// Request model for updating a user
export interface UserUpdate {
  email?: string;  // Optional email update
  is_active?: boolean;  // Optional active status update
}

// Response model for user info
export interface UserResponse {
  id: string;
  name?: string;
  email: string;
  is_active: boolean;
  created_at: Date;
  updated_at: Date;
}

// Zod schema for validation
export const UserSchema = z.object({
  id: z.string().uuid(),
  name: z.string().optional(),
  email: z.string().email(),
  created_at: z.coerce.date(),
  updated_at: z.coerce.date(),
  is_active: z.boolean(),
});

export const UserCreateSchema = z.object({
  name: z.string().max(255).optional(),
  email: z.string().email(),
  password: z.string().min(8).max(255).optional(),
  is_active: z.boolean().optional().default(true),
});

export const UserUpdateSchema = z.object({
  email: z.string().email().optional(),
  is_active: z.boolean().optional(),
});
