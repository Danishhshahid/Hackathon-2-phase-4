# Implementation Plan: Core Task Management Backend

**Branch**: `1-task-backend` | **Date**: 2026-01-16 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/1-task-backend/spec.md`

## Summary

Implement a RESTful JSON API backend for task management with strict user-level data isolation. The backend provides CRUD operations for tasks (create, read, update, delete) and completion status toggling. All operations enforce user ownership at the database query level to prevent cross-user data access. The system uses FastAPI for the API layer, SQLModel for ORM, and Neon Serverless PostgreSQL for data persistence.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.104+, SQLModel 0.0.14+, Pydantic 2.5+, asyncpg 0.29+, PyJWT 2.8+
**Storage**: Neon Serverless PostgreSQL (connection pooling via asyncpg)
**Testing**: pytest 7.4+, httpx 0.25+ (for async API testing)
**Target Platform**: Linux/Windows server (async-compatible runtime)
**Project Type**: Single backend service (API-only, no frontend)
**Performance Goals**: <500ms p95 latency for CRUD operations, support 100+ concurrent requests
**Constraints**: Stateless async handlers, serverless-optimized connection pooling, JWT-based authentication (Better Auth integration)
**Scale/Scope**: Single-tenant per user_id, ~1000 tasks per user expected, 100+ concurrent users
**Authentication**: JWT tokens issued by Better Auth (Next.js frontend), verified by FastAPI backend using shared secret

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Correctness of API Behavior and Data Persistence
- ✅ All endpoints will have explicit contracts (OpenAPI schema)
- ✅ SQLModel ensures type-safe database operations
- ✅ Pydantic validation enforces input/output correctness

### Principle II: Clear, Predictable RESTful Design
- ✅ Standard REST conventions: GET /tasks, POST /tasks, PUT /tasks/{id}, DELETE /tasks/{id}
- ✅ HTTP methods match operations (GET=read, POST=create, PUT=update, DELETE=delete)
- ✅ Status codes follow REST standards (200, 201, 400, 404, 500)

### Principle III: Strong Data Ownership Guarantees
- ✅ Task model includes user_id field (non-nullable)
- ✅ All queries filter by user_id at SQLModel level
- ✅ No cross-user access possible (enforced in database layer)

### Principle IV: Maintainable and Modular Backend Architecture
- ✅ Clear separation: models/ (data), routes/ (API), services/ (business logic)
- ✅ Dependency injection for database sessions
- ✅ Single responsibility per module

### Principle V: Performance Suitable for Serverless Databases
- ✅ Connection pooling configured for Neon Serverless
- ✅ Async handlers prevent blocking
- ✅ Indexes on user_id and id fields
- ✅ No N+1 queries (single query per operation)

### Principle VI: Strong Identity Verification and API Security
- ✅ All protected endpoints require valid JWT authentication
- ✅ User identity derived exclusively from verified JWT tokens
- ✅ Authentication enforced before business logic execution (FastAPI dependency injection)
- ✅ Stateless authentication design (no session storage)
- ✅ JWT signature and expiry verified on every request
- ✅ Proper HTTP status codes (401 Unauthorized, 403 Forbidden)
- ✅ JWT secret managed via environment variables only
- ✅ Authentication logic separated using dependency injection pattern

**Status**: ✅ All constitutional requirements satisfied (including JWT authentication per ADR-002)

## Project Structure

### Documentation (this feature)

```text
specs/1-task-backend/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 output (technology decisions)
├── data-model.md        # Phase 1 output (entity design)
├── quickstart.md        # Phase 1 output (setup guide)
└── contracts/           # Phase 1 output (API contracts)
    └── openapi.yaml     # OpenAPI 3.0 specification
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── auth/
│   │   ├── __init__.py      # Authentication module exports
│   │   ├── jwt_utils.py     # JWT verification utilities
│   │   └── dependencies.py  # FastAPI authentication dependencies
│   ├── models/
│   │   └── task.py          # Task SQLModel definition
│   ├── routes/
│   │   └── tasks.py         # Task API endpoints (JWT-protected)
│   ├── services/
│   │   └── task_service.py  # Task business logic
│   ├── database.py          # Database connection and session management
│   ├── config.py            # Environment configuration (includes JWT_SECRET_KEY)
│   └── main.py              # FastAPI application entry point
├── tests/
│   ├── test_task_routes.py  # API endpoint tests
│   └── test_task_service.py # Service layer tests
├── requirements.txt         # Python dependencies (includes PyJWT)
├── .env.example             # Environment variable template (includes JWT_SECRET_KEY)
└── README.md                # Backend setup instructions (includes JWT setup)
```

**Structure Decision**: Single backend service structure chosen because this is an API-only backend without frontend components. All code resides in `backend/` directory with clear separation between models, routes, and services following FastAPI best practices.

## Complexity Tracking

No constitutional violations requiring justification.
