# API Contracts: Stateless Conversational Backend (FastAPI + OpenAI Agents SDK)

## Overview
This document defines the API contracts for the stateless conversational backend, specifying endpoints, request/response formats, and error handling.

## Base Configuration
- **Base URL**: `/api/v1` (version may be incremented in future)
- **Content-Type**: `application/json`
- **Authentication**: JWT tokens via `Authorization: Bearer <token>` header
- **Response Format**: JSON

## Endpoints

### 1. Chat Endpoint
**Method**: `POST`
**Path**: `/chat`
**Description**: Main endpoint for sending messages to the AI agent and receiving responses

#### Request
**Headers**:
- `Authorization: Bearer <jwt_token>` (Required)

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

**Validation Error (400)**:
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "field": "message",
        "issue": "Message cannot be empty"
      }
    ]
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

**Rate Limit (429)**:
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded, please try again later"
  }
}
```

### 2. Get Conversation History
**Method**: `GET`
**Path**: `/conversations/{conversation_id}`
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
**Forbidden (403)**: Same as above
**Not Found (404)**:
```json
{
  "success": false,
  "error": {
    "code": "CONVERSATION_NOT_FOUND",
    "message": "The specified conversation does not exist"
  }
}
```

### 3. List User Conversations
**Method**: `GET`
**Path**: `/conversations`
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

### 4. Delete Conversation
**Method**: `DELETE`
**Path**: `/conversations/{conversation_id}`
**Description**: Delete a specific conversation (and all its messages)

#### Request
**Headers**:
- `Authorization: Bearer <jwt_token>` (Required)

**Path Parameters**:
- `conversation_id`: UUID of the conversation to delete

#### Successful Response (200 OK)
```json
{
  "success": true,
  "message": "Conversation deleted successfully"
}
```

## Error Codes Reference

| Code | HTTP Status | Description |
|------|-------------|-------------|
| UNAUTHORIZED | 401 | Invalid or expired JWT token |
| FORBIDDEN_CONVERSATION_ACCESS | 403 | User attempting to access another user's conversation |
| CONVERSATION_NOT_FOUND | 404 | Specified conversation does not exist |
| VALIDATION_ERROR | 400 | Request data validation failed |
| PROCESSING_ERROR | 500 | Internal server error during agent processing |
| RATE_LIMIT_EXCEEDED | 429 | User has exceeded rate limits |

## Authentication and Authorization

### JWT Token Requirements
- All protected endpoints require valid JWT in `Authorization` header
- Token must contain user identity information
- Tokens must be validated server-side before processing requests
- Expired tokens must result in 401 responses

### Permission Checks
- Conversation access must be validated against authenticated user
- Users can only access conversations they own
- Conversation ownership determined by user_id field in database

## Rate Limiting
- API should implement rate limiting per user
- Reasonable limits to prevent abuse while allowing normal usage
- Rate limit information may be included in response headers

## Response Consistency
- All responses follow the format: `{success: boolean, data?: any, error?: any, message?: string}`
- Success responses return 200 status with `success: true` and `data` field
- Error responses return appropriate HTTP status with `success: false` and `error` field