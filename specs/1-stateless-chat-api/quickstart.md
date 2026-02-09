# Quickstart Guide: Stateless Conversational Backend

## Overview
This guide provides the essential information needed to get the stateless conversational backend up and running locally for development and testing.

## Prerequisites
- Python 3.11+
- pip package manager
- Access to Neon Serverless PostgreSQL instance
- OpenAI API key
- Better Auth configuration (for JWT authentication)

## Setup Instructions

### 1. Clone and Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the backend directory with the following variables:

```env
# Database Configuration
DATABASE_URL="postgresql://username:password@neon-serverless-host.region.neon.tech/dbname"

# OpenAI Configuration
OPENAI_API_KEY="your-openai-api-key"

# Authentication Configuration
AUTH_SECRET="your-auth-secret-for-jwt-signing"

# Server Configuration
HOST="0.0.0.0"
PORT=8000
DEBUG=False
```

### 5. Database Setup
Initialize the database with required tables:

```bash
# Run database migrations (when implemented)
python -m src.main init_db
```

### 6. Run the Development Server
```bash
cd src
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Interaction Examples

### 1. Start a New Conversation
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, how are you today?"
  }'
```

### 2. Continue an Existing Conversation
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me more about that topic",
    "conversation_id": "YOUR_EXISTING_CONVERSATION_ID"
  }'
```

### 3. Get Conversation History
```bash
curl -X GET http://localhost:8000/api/v1/conversations/YOUR_CONVERSATION_ID \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. List User's Conversations
```bash
curl -X GET http://localhost:8000/api/v1/conversations \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Key Architecture Points

### Stateless Request Flow
Each request to the chat endpoint follows this flow:
1. JWT authentication and user ID extraction
2. Conversation history retrieval from database
3. OpenAI Agent SDK processing with full context
4. Response and user message persistence to database
5. Return agent response to client

### Data Models
The system uses three primary models:
- `User`: Authentication and ownership
- `Conversation`: Container for related messages
- `Message`: Individual exchanges between user and agent

### Error Handling
The system handles various error scenarios:
- Authentication failures (401)
- Authorization issues (403)
- Validation problems (400)
- Agent processing errors (500)
- Rate limiting (429)

## Running Tests
```bash
# Run all tests
pytest

# Run specific test suites
pytest tests/unit/
pytest tests/integration/
pytest tests/contract/
```

## Development Best Practices

### Code Organization
- Models in `src/models/`: SQLModel database models
- Services in `src/services/`: Business logic and agent orchestration
- API in `src/api/`: Route definitions and request handling
- Dependencies in `src/api/deps.py`: Authentication and authorization

### Data Access
- All database access through SQLModel ORM
- Queries must be scoped by user ID for security
- Use async database operations for performance

### Authentication
- JWT validation occurs at dependency level
- User identity injected into request handlers
- All conversation access validated against authenticated user

## Deployment Notes
- For production, ensure SSL is enabled
- Database connection pooling configured for performance
- Proper secret management in production environment
- Load balancer configuration should not require sticky sessions (stateless design)

## Troubleshooting

### Common Issues
- **Database Connection**: Verify DATABASE_URL is correctly configured
- **Authentication**: Ensure JWT tokens are valid and not expired
- **OpenAI API**: Verify OPENAI_API_KEY is set and has proper permissions

### Logging
- Application logs help diagnose request processing issues
- Database logs assist with performance optimization
- API call logs show interaction patterns and errors