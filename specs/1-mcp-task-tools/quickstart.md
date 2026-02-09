# Quickstart Guide: MCP Server and Task Tools

## Overview
This guide provides the essential information needed to get the MCP Server and Task Tools up and running locally for development and testing.

## Prerequisites
- Python 3.11+
- pip package manager
- Access to Neon Serverless PostgreSQL instance
- Official MCP SDK installation
- MCP-compatible AI agent for testing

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

# Authentication Configuration
JWT_SECRET_KEY="a-very-long-secret-key-at-least-32-characters-long-for-security"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Server Configuration
ENVIRONMENT="development"
LOG_LEVEL="info"
CORS_ORIGINS="http://localhost:3000,http://127.0.0.1:3000"
MAX_CONNECTIONS=10

# MCP Configuration
MCP_SERVER_HOST="0.0.0.0"
MCP_SERVER_PORT=8000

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

## MCP Tool Interaction Examples

### 1. Register MCP Tools with an AI Agent
The server exposes MCP-compliant tools that can be registered with any MCP-compatible AI agent:

```python
# Example of registering tools with an agent
from mcp_client import MCPClient

client = MCPClient("http://localhost:8000/mcp")
registered_tools = client.list_tools()
print(f"Available tools: {registered_tools}")
```

### 2. Create a Task via MCP Tool
Example tool invocation for creating a task:

```json
{
  "method": "tools/create_task",
  "params": {
    "title": "Complete project proposal",
    "description": "Write and submit the project proposal document",
    "status": "pending"
  }
}
```

### 3. Retrieve a Task via MCP Tool
Example tool invocation for retrieving a task:

```json
{
  "method": "tools/get_task",
  "params": {
    "task_id": "your-task-uuid-here"
  }
}
```

### 4. Update a Task via MCP Tool
Example tool invocation for updating a task:

```json
{
  "method": "tools/update_task",
  "params": {
    "task_id": "your-task-uuid-here",
    "title": "Updated task title",
    "status": "in-progress"
  }
}
```

### 5. Delete a Task via MCP Tool
Example tool invocation for deleting a task:

```json
{
  "method": "tools/delete_task",
  "params": {
    "task_id": "your-task-uuid-here"
  }
}
```

### 6. List Tasks via MCP Tool
Example tool invocation for listing tasks:

```json
{
  "method": "tools/list_tasks",
  "params": {}
}
```

## Key Architecture Points

### Stateless Tool Execution
Each MCP tool invocation follows this flow:
1. Authentication and user ID extraction from the JWT token
2. Parameter validation against MCP specification
3. Database retrieval of any required context
4. Tool execution with authenticated user context
5. Response and state persistence to database
6. Return MCP-compliant response to the agent

### Data Models
The system uses several primary models:
- `User`: Authentication and ownership
- `Task`: The primary work items managed through tools
- `TaskHistory`: Audit trail for task changes
- `MCPToolInvocation`: Records of tool usage for audit and debugging

### Error Handling
The system handles various error scenarios:
- Authentication failures in the standard HTTP format
- Authorization issues (trying to access another user's tasks)
- Validation problems with tool parameters
- Database operation failures
- MCP protocol compliance issues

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
- Services in `src/services/`: Business logic and tool orchestration
- API in `src/api/`: MCP server implementation and route definitions
- MCP Tools in `mcp_tools/`: Individual tool implementations
- Dependencies in `src/api/deps.py`: Authentication and authorization

### Data Access
- All database access through SQLModel ORM
- Queries must be scoped by user ID for security
- Use async database operations for performance

### Authentication
- User identity derived from JWT authentication context
- All tool operations validated against authenticated user
- All task access checked for proper ownership

## Deployment Notes
- For production, ensure SSL is enabled for API connections
- Database connection pooling configured for performance
- Proper secret management in production environment
- JWT tokens should have appropriate expiration settings

## Troubleshooting

### Common Issues
- **Database Connection**: Verify DATABASE_URL is correctly configured
- **MCP Registration**: Ensure the MCP server is properly exposing tool endpoints
- **Authentication**: Verify JWT_SECRET_KEY is at least 32 characters and properly configured
- **Tool Invocation**: Check that tool parameters match the expected schema

### Logging
- Application logs help diagnose tool execution issues
- Database logs assist with performance optimization
- API logs show agent interactions and errors