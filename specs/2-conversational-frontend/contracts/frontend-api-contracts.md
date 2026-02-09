# Frontend API Contracts: Conversational Frontend (OpenAI ChatKit TODO App)

## Overview
This document defines the frontend's interaction patterns with backend APIs, specifying request/response formats, authentication requirements, and error handling for the conversational interface.

## Base Configuration
- **Frontend Framework**: OpenAI ChatKit with Next.js
- **Authentication**: Better Auth via HTTP Bearer tokens
- **API Communication**: RESTful endpoints with JSON payloads
- **Response Format**: JSON

## Authentication Flow

### 1. Initial Authentication
**Trigger**: User visits application for the first time
**Process**:
1. Check for existing authentication session via Better Auth
2. If no session exists, redirect to authentication flow
3. Upon successful authentication, store session information
4. Proceed to main application interface

#### Successful Authentication Response
```json
{
  "success": true,
  "user": {
    "id": "UUID of the authenticated user",
    "email": "user@example.com",
    "name": "User Name"
  },
  "tokens": {
    "access_token": "JWT access token",
    "expires_in": 1800
  }
}
```

#### Failed Authentication Response
```json
{
  "success": false,
  "error": {
    "code": "AUTHENTICATION_FAILED",
    "message": "Invalid credentials or authentication service unavailable"
  }
}
```

### 2. Token Refresh
**Trigger**: Access token nears expiration during active session
**Process**:
1. Automatically refresh token using Better Auth refresh mechanism
2. Update all subsequent requests with new token
3. If refresh fails, redirect to login

## Chat API Interactions

### 1. Send Message to Backend
**Method**: `POST`
**Path**: `/api/v1/chat`
**Description**: Send a user message to the backend for AI processing

#### Request
**Headers**:
- `Authorization: Bearer <jwt_token>` (Required)
- `Content-Type: application/json`

**Body**:
```json
{
  "message": "User's message content",
  "conversation_id": "Optional UUID for existing conversation, omit for new conversation",
  "metadata": {
    // Optional additional context
  }
}
```

**Request Validation**:
- `message` is required and must be non-empty string
- `conversation_id` must be valid UUID format if provided
- `message` length must be within reasonable limits (e.g., max 10000 characters)

#### Successful Response (200 OK)
```json
{
  "success": true,
  "data": {
    "conversation_id": "UUID of the conversation",
    "response": {
      "content": "Agent's response content",
      "timestamp": "ISO 8601 timestamp",
      "role": "assistant"
    },
    "message_id": "UUID of the saved message",
    "status": "completed"
  }
}
```

#### Error Responses

**Unauthorized (401)**:
```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid or expired authentication token"
  }
}
```

**Processing Error (500)**:
```json
{
  "success": false,
  "error": {
    "code": "PROCESSING_ERROR",
    "message": "Failed to process the agent response"
  }
}
```

### 2. Get Conversation History
**Method**: `GET`
**Path**: `/api/v1/conversations/{conversation_id}`
**Description**: Retrieve the history of messages in a specific conversation

#### Request
**Headers**:
- `Authorization: Bearer <jwt_token>` (Required)

**Path Parameters**:
- `conversation_id`: UUID of the conversation to retrieve

#### Successful Response (200 OK)
```json
{
  "success": true,
  "data": {
    "conversation": {
      "id": "UUID of the conversation",
      "title": "Optional title",
      "created_at": "ISO 8601 timestamp",
      "updated_at": "ISO 8601 timestamp",
      "messages": [
        {
          "id": "UUID of the message",
          "role": "user|assistant",
          "content": "Message content",
          "timestamp": "ISO 8601 timestamp"
        }
      ]
    }
  }
}
```

#### Error Responses

**Unauthorized (401)**: Same as above
**Forbidden (403)**:
```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN_CONVERSATION_ACCESS",
    "message": "Access denied to the specified conversation"
  }
}
```

### 3. List User Conversations
**Method**: `GET`
**Path**: `/api/v1/conversations`
**Description**: List all conversations for the authenticated user

#### Request
**Headers**:
- `Authorization: Bearer <jwt_token>` (Required)

**Query Parameters**:
- `page`: Optional page number (default: 1)
- `limit`: Optional limit per page (default: 10, max: 50)
- `sort_by`: Optional field to sort by (default: "updated_at")
- `order`: Optional sort order ("asc" or "desc", default: "desc")

#### Successful Response (200 OK)
```json
{
  "success": true,
  "data": {
    "conversations": [
      {
        "id": "UUID of the conversation",
        "title": "Optional title",
        "created_at": "ISO 8601 timestamp",
        "updated_at": "ISO 8601 timestamp",
        "message_count": 5
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 10,
      "total": 25,
      "has_next": true,
      "has_previous": false
    }
  }
}
```

## Better Auth Integration

### 1. Session Verification
**Method**: `GET`
**Path**: `/api/auth/session`
**Description**: Verify current authentication session

#### Successful Response (200 OK)
```json
{
  "user": {
    "id": "UUID of the user",
    "email": "user@example.com",
    "name": "User Name"
  },
  "expires": "ISO 8601 expiration timestamp"
}
```

#### Unauthenticated Response (401)
```json
{
  "error": "Unauthorized"
}
```

### 2. Logout
**Method**: `POST`
**Path**: `/api/auth/logout`
**Description**: End the current authentication session

#### Successful Response (200 OK)
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

## Error Handling Strategy

### Frontend Error Categories

1. **Authentication Errors**:
   - Occur when JWT tokens are invalid, expired, or missing
   - Result in redirect to login page
   - User session data cleared appropriately

2. **Network Errors**:
   - Occur when API requests fail due to connectivity issues
   - Display user-friendly error messages
   - Implement automatic retry with exponential backoff

3. **Backend Processing Errors**:
   - Occur when the backend fails to process requests
   - Display appropriate error messages to user
   - Log for debugging purposes

4. **Validation Errors**:
   - Occur when request parameters don't meet requirements
   - Display specific error messages about what needs correction
   - Highlight problematic form fields if applicable

### Error Recovery Patterns

1. **Automatic Retry**: For network-related errors, implement automatic retry with exponential backoff
2. **Graceful Degradation**: When AI services are unavailable, provide appropriate fallback messages
3. **Session Recovery**: Preserve user input during authentication failures for seamless re-authentication
4. **Offline Support**: Queue messages for sending when connectivity is restored (conceptual, would require additional implementation)

## Performance Considerations

### Request Optimization
- Implement request batching where appropriate
- Use HTTP caching headers for infrequently changing data
- Implement optimistic UI updates where appropriate
- Defer non-critical requests during initial load

### Response Optimization
- Implement proper pagination for large datasets
- Use efficient data serialization formats
- Implement proper compression for large responses
- Cache responses appropriately on the client side

## Security Considerations

### Token Management
- Store tokens securely (preferably in httpOnly cookies, otherwise in memory)
- Implement proper token refresh mechanisms
- Clear tokens on logout or session expiration
- Never log tokens or include in error messages

### Input Sanitization
- Sanitize all user inputs before sending to backend
- Validate all data received from backend before displaying
- Implement proper XSS protection measures
- Use proper encoding for all displayed content

## Client-Side State Management

### Conversation State Updates
- Update UI immediately when sending messages (optimistic update)
- Adjust state when server response is received
- Handle message status updates (sent, delivered, read)
- Manage loading states during AI processing

### Error State Management
- Track error states separately from data states
- Implement proper error boundaries for React components
- Provide clear error messages to users
- Log errors appropriately for debugging

## Testing Considerations

### Contract Testing
- Verify all API responses match expected formats
- Test error response handling
- Validate authentication flow scenarios
- Test edge cases for conversation management

### Integration Testing
- Test complete user flows from authentication to conversation
- Verify proper error handling during network failures
- Test token refresh scenarios
- Validate data consistency between frontend and backend