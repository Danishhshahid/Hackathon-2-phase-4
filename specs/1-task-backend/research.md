# Research: Core Task Management Backend

**Feature**: 1-task-backend
**Date**: 2026-01-16
**Purpose**: Document technology decisions and best practices for implementation

## Technology Stack Decisions

### 1. FastAPI (Web Framework)

**Decision**: Use FastAPI 0.104+ as the web framework

**Rationale**:
- Native async/await support for high concurrency
- Automatic OpenAPI documentation generation
- Built-in Pydantic validation for request/response
- Excellent performance (comparable to Node.js and Go)
- Type hints enable IDE support and reduce bugs
- Dependency injection system for database sessions

**Alternatives Considered**:
- Flask: Lacks native async support, requires extensions
- Django: Too heavyweight for API-only backend, includes unnecessary features
- Starlette: Lower-level, FastAPI is built on top with better DX

**Best Practices**:
- Use async route handlers for all database operations
- Leverage dependency injection for database sessions
- Use Pydantic models for request/response validation
- Enable CORS middleware for frontend integration
- Use APIRouter for modular route organization

### 2. SQLModel (ORM)

**Decision**: Use SQLModel 0.0.14+ as the ORM

**Rationale**:
- Combines SQLAlchemy and Pydantic (single model definition)
- Type-safe database operations with Python type hints
- Automatic validation of database models
- Async support via SQLAlchemy 2.0
- Reduces boilerplate (no separate ORM and validation models)
- Created by FastAPI author (excellent integration)

**Alternatives Considered**:
- SQLAlchemy alone: Requires separate Pydantic models (duplication)
- Tortoise ORM: Less mature, smaller ecosystem
- Raw SQL: No type safety, more error-prone

**Best Practices**:
- Define models with SQLModel (inherits from SQLModel and table=True)
- Use async session for all database operations
- Add indexes on frequently queried fields (user_id, id)
- Use relationship() for foreign keys (future auth integration)
- Leverage Pydantic validation in model definitions

### 3. Neon Serverless PostgreSQL (Database)

**Decision**: Use Neon Serverless PostgreSQL as the database

**Rationale**:
- Serverless architecture (auto-scaling, pay-per-use)
- PostgreSQL compatibility (standard SQL, ACID guarantees)
- Built-in connection pooling
- Instant branching for development/testing
- No infrastructure management required
- Excellent for hackathon constraints (quick setup)

**Alternatives Considered**:
- Traditional PostgreSQL: Requires server management
- SQLite: Not suitable for multi-user production
- MySQL: Less feature-rich than PostgreSQL

**Best Practices**:
- Use connection pooling (asyncpg with pool_size=10, max_overflow=20)
- Configure statement timeout (30 seconds)
- Use prepared statements (SQLModel handles this)
- Minimize connection lifetime (close after request)
- Use environment variables for connection string

### 4. Connection Pooling Strategy

**Decision**: Use asyncpg with connection pooling optimized for serverless

**Configuration**:
```python
# Recommended pool settings for Neon Serverless
pool_size = 10          # Concurrent connections
max_overflow = 20       # Additional connections under load
pool_timeout = 30       # Wait time for connection (seconds)
pool_recycle = 3600     # Recycle connections after 1 hour
```

**Rationale**:
- Neon Serverless has connection limits per project
- Pooling reduces connection overhead (critical for serverless)
- asyncpg is the fastest PostgreSQL driver for Python
- Prevents connection exhaustion under load

**Best Practices**:
- Use async context managers for sessions
- Close sessions after each request (FastAPI dependency)
- Monitor connection pool metrics
- Configure timeouts to prevent hanging connections

### 5. Async Patterns

**Decision**: Use async/await throughout the application

**Rationale**:
- Non-blocking I/O for database operations
- Better concurrency (handle 100+ concurrent requests)
- Required for serverless efficiency
- FastAPI and SQLModel both support async

**Best Practices**:
- All route handlers use `async def`
- All database operations use `await`
- Use `async with` for session management
- Avoid blocking operations in async handlers
- Use `asyncio.gather()` for parallel operations (if needed)

## API Design Patterns

### RESTful Conventions

**Endpoints**:
- `GET /tasks` - List all tasks for user
- `POST /tasks` - Create new task
- `GET /tasks/{task_id}` - Get specific task
- `PUT /tasks/{task_id}` - Update task
- `PATCH /tasks/{task_id}/complete` - Toggle completion
- `DELETE /tasks/{task_id}` - Delete task

**HTTP Status Codes**:
- 200 OK - Successful GET, PUT, PATCH
- 201 Created - Successful POST
- 400 Bad Request - Validation errors
- 404 Not Found - Task not found or not owned by user
- 500 Internal Server Error - Database or server errors

**Request/Response Format**:
- All requests/responses use JSON
- Request bodies validated with Pydantic models
- Response bodies match OpenAPI schema
- Error responses include detail message

### User Ownership Enforcement

**Strategy**: Filter all queries by user_id at database level

**Implementation**:
```python
# All queries include user_id filter
tasks = await session.exec(
    select(Task).where(Task.user_id == user_id)
)
```

**Rationale**:
- Prevents cross-user data access at query level
- No application logic can bypass this (enforced in database layer)
- Simpler than row-level security (sufficient for this use case)

## Validation Strategy

**Input Validation**:
- Pydantic models for request bodies
- Field validators for title length (1-200 chars)
- Optional description (max 1000 chars)
- user_id required in all requests (header or query param)

**Output Validation**:
- Response models ensure consistent format
- Timestamps in ISO 8601 format
- Boolean completion status (true/false)

## Error Handling

**Strategy**: Centralized exception handling with FastAPI exception handlers

**Error Types**:
- ValidationError (400) - Invalid input data
- NotFoundError (404) - Task not found or not owned
- DatabaseError (500) - Database connection or query errors

**Error Response Format**:
```json
{
  "detail": "Human-readable error message",
  "error_code": "TASK_NOT_FOUND",
  "field": "task_id" // Optional, for validation errors
}
```

## Testing Strategy

**Unit Tests**:
- Test service layer logic independently
- Mock database sessions
- Verify ownership enforcement

**Integration Tests**:
- Test API endpoints end-to-end
- Use test database (Neon branch)
- Verify request/response contracts
- Test error scenarios

**Test Tools**:
- pytest for test framework
- httpx for async HTTP client
- pytest-asyncio for async test support

## Environment Configuration

**Required Variables**:
- `DATABASE_URL` - Neon PostgreSQL connection string
- `ENVIRONMENT` - dev/staging/production
- `LOG_LEVEL` - debug/info/warning/error

**Optional Variables**:
- `CORS_ORIGINS` - Allowed frontend origins (comma-separated)
- `MAX_CONNECTIONS` - Database pool size (default: 10)

## Summary

All technology decisions align with constitutional principles:
- FastAPI + SQLModel ensure correctness and type safety
- RESTful design provides predictable API
- Query-level user_id filtering guarantees data ownership
- Modular architecture (models/routes/services) ensures maintainability
- Async + connection pooling optimize for serverless performance
