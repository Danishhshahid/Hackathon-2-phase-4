/** Configuration settings for the conversational frontend */
export const config = {
  // API Configuration
  API_BASE_URL: process.env.NEXT_PUBLIC_CHATBOT_API_URL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',

  // Authentication Configuration
  AUTH_COOKIE_NAME: 'mcp_auth_token',
  TOKEN_REFRESH_THRESHOLD: 5 * 60 * 1000, // 5 minutes in milliseconds

  // Chat Configuration
  CHAT_DEFAULT_MODEL: 'gpt-4',
  CHAT_MAX_RETRIES: 3,
  CHAT_TIMEOUT_MS: 30000, // 30 seconds

  // UI Configuration
  UI_ANIMATION_DURATION: 300, // 300ms for UI transitions
  UI_EMOJI_SUPPORT: true,

  // Error Handling
  ERROR_RETRY_DELAY_MS: 1000, // 1 second delay before retrying failed requests
};

// Type for the configuration object
export type Config = typeof config;

// Validate required environment variables at startup
if (typeof window !== 'undefined') {
  // Client-side validation
  if (!process.env.NEXT_PUBLIC_CHATBOT_API_URL && !process.env.NEXT_PUBLIC_API_BASE_URL) {
    console.warn('NEXT_PUBLIC_CHATBOT_API_URL is not set, using default value');
  }
} else {
  // Server-side validation (during build)
  if (!process.env.API_BASE_URL) {
    console.warn('API_BASE_URL is not set, using default value');
  }
}