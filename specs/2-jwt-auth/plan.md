# Implementation Plan: JWT Authentication and API Security

**Branch**: `2-jwt-auth` | **Date**: 2026-01-16 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/2-jwt-auth/spec.md`

## Summary

Implement stateless JWT-based authentication for the FastAPI backend to verify tokens issued by Better Auth (Next.js frontend). The authentication system extracts user identity from verified tokens, enforces authentication before business logic execution, and rejects invalid, expired, or missing tokens. All protected endpoints consistently enforce authentication using FastAPI dependency injection, maintaining stateless operation without server-side session storage.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.104+, PyJWT 2.8+, Pydantic 2.5+, python-dotenv 1.0+
**Storage**: No database required (stateless authentication)
**Testing**: pytest 7.4+, httpx 0.25+ (for async API testing)
**Target Platform**: Linux/Windows server (async-compatible runtime)
**Project Type**: Backend authentication module (integrates with existing task backend)
**Performance Goals**: <50ms token verification latency, support 1000+ concurrent authentications
**Constraints**: Stateless operation, shared secret with frontend, no session storage, HS256 algorithm
**Scale/Scope**: Verify tokens for all protected endpoints, support 100+ concurrent users
**Authentication**: JWT tokens issued by Better Auth, verified using shared secret (HS256)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Correctness of API Behavior and Data Persistence
- ✅ Authentication behavior explicitly defined (verify signature, check expiry, extract user_id)
- ✅ Error responses clearly specified (401 for auth failures, 403 for authorization failures)
- ✅ No data persistence required (stateless authentication)

### Principle II: Clear, Predictable RESTful Design
- ✅ Standard Bearer token authentication (Authorization header)
- ✅ HTTP status codes follow REST standards (401 Unauthorized, 403 Forbidden)
- ✅ Authentication errors return standard error format

### Principle III: Strong Data Ownership Guarantees
- ✅ User identity extracted from verified tokens only
- ✅ Authorization checks ensure users access only their own resources
- ✅ No cross-user access possible (enforced at authentication layer)

### Principle IV: Maintainable and Modular Backend Architecture
- ✅ Clear separation: auth/ module (JWT utils, dependencies) separate from business logic
- ✅ Dependency injection for authentication (FastAPI Depends pattern)
- ✅ Single responsibility: authentication module only handles token verification

### Principle V: Performance Suitable for Serverless Databases
- ✅ No database queries for authentication (stateless token verification)
- ✅ Async-compatible authentication dependencies
- ✅ Minimal latency overhead (<50ms token verification)

### Principle VI: Strong Identity Verification and API Security
- ✅ All protected endpoints require valid JWT authentication
- ✅ User identity derived exclusively from verified JWT tokens
- ✅ Authentication enforced before business logic (dependency injection)
- ✅ Stateless authentication design (no session storage)
- ✅ JWT signature and expiry verified on every request
- ✅ Proper HTTP status codes (401 Unauthorized, 403 Forbidden)
- ✅ JWT secret managed via environment variables only
- ✅ Authentication logic separated using dependency injection pattern

**Status**: ✅ All constitutional requirements satisfied (JWT authentication per ADR-002)

## Project Structure

### Documentation (this feature)

```text
specs/2-jwt-auth/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 output (JWT best practices)
├── quickstart.md        # Phase 1 output (setup and testing guide)
├── adr/
│   └── 002-jwt-authentication.md  # Architecture decision record
└── contracts/
    └── authentication.md  # Authentication API documentation
```

### Source Code (integrates with existing backend)

```text
backend/
├── src/
│   ├── auth/
│   │   ├── __init__.py          # Authentication module exports
│   │   ├── jwt_utils.py         # JWT verification utilities
│   │   ├── dependencies.py      # FastAPI authentication dependencies
│   │   └── exceptions.py        # Authentication exception handlers
│   ├── config.py                # Add JWT_SECRET_KEY, JWT_ALGORITHM
│   └── main.py                  # Register authentication exception handlers
├── tests/
│   ├── test_jwt_utils.py        # JWT verification tests
│   └── test_auth_dependencies.py # Authentication dependency tests
├── requirements.txt             # Add PyJWT>=2.8.0
└── .env.example                 # Add JWT_SECRET_KEY placeholder
```

**Structure Decision**: Authentication module integrates with existing backend structure. The `auth/` module is self-contained and can be applied to any protected endpoint using FastAPI dependency injection.

## Complexity Tracking

No constitutional violations requiring justification.

**Justification for JWT over sessions**: Per ADR-002, JWT-based authentication chosen for stateless operation, horizontal scalability, and service independence. Complexity of token verification is justified by eliminating session storage and enabling serverless deployment.

## Phase 0: Research & Decisions

### Research Topics

1. **JWT Best Practices**
   - Token structure and required claims (user_id, exp, iat)
   - Signature algorithms (HS256 vs RS256)
   - Token expiration strategies
   - Security considerations (secret management, token size limits)

2. **FastAPI Authentication Patterns**
   - Dependency injection for authentication
   - Exception handling for auth failures
   - Bearer token extraction from headers
   - Integration with existing endpoints

3. **PyJWT Library Usage**
   - Token decoding and verification
   - Signature validation
   - Expiration checking
   - Error handling for invalid tokens

### Decisions Made

**Decision 1: HS256 Algorithm**
- **Rationale**: Symmetric algorithm (HS256) chosen for simplicity and performance. Frontend and backend share the same secret key. Asymmetric algorithms (RS256) add complexity without benefit for this use case.
- **Alternatives**: RS256 (asymmetric) - rejected due to added complexity of key pair management

**Decision 2: FastAPI Dependency Injection**
- **Rationale**: Use FastAPI's `Depends` pattern for authentication. This ensures authentication runs before endpoint logic and provides clean separation of concerns.
- **Alternatives**: Middleware-based authentication - rejected because dependency injection provides better control and clearer error handling per endpoint

**Decision 3: Bearer Token Format**
- **Rationale**: Standard `Authorization: Bearer <token>` header format. Industry standard, supported by all HTTP clients, clear separation from other auth methods.
- **Alternatives**: Custom header - rejected for lack of standardization

**Decision 4: Environment-Based Secret Management**
- **Rationale**: JWT secret loaded from environment variables only. Never hardcoded. Supports different secrets per environment (dev, staging, prod).
- **Alternatives**: Config files - rejected due to risk of accidental commits

## Phase 1: Design & Contracts

### Authentication Flow

```
1. Client Request
   ↓
2. Extract Bearer Token from Authorization Header
   ↓
3. Decode JWT Token
   ↓
4. Verify Signature (using shared secret)
   ↓
5. Check Expiration (exp claim)
   ↓
6. Extract User ID (user_id claim)
   ↓
7. Inject User ID into Endpoint Handler
   ↓
8. Execute Business Logic
```

**Error Paths**:
- Missing token → 401 Unauthorized
- Invalid signature → 401 Unauthorized
- Expired token → 401 Unauthorized
- Missing claims → 401 Unauthorized
- User accessing other user's resource → 403 Forbidden

### Module Design

**auth/jwt_utils.py**:
```python
def verify_jwt_token(token: str, secret: str, algorithm: str) -> dict:
    """
    Verify JWT token and extract claims.

    Args:
        token: JWT token string
        secret: Shared secret key
        algorithm: JWT algorithm (HS256)

    Returns:
        dict: Token payload with claims

    Raises:
        InvalidTokenError: Token invalid, expired, or tampered
    """
```

**auth/dependencies.py**:
```python
async def get_current_user(
    authorization: str = Header(None)
) -> str:
    """
    FastAPI dependency to extract and verify authentication token.

    Args:
        authorization: Authorization header value

    Returns:
        str: Authenticated user ID

    Raises:
        HTTPException: 401 if token missing/invalid/expired
    """
```

**auth/exceptions.py**:
```python
class AuthenticationError(Exception):
    """Base exception for authentication failures"""

class InvalidTokenError(AuthenticationError):
    """Token is invalid, expired, or tampered"""

class MissingTokenError(AuthenticationError):
    """Authorization header missing or malformed"""
```

### Integration with Existing Endpoints

**Before (query parameter authentication)**:
```python
@router.get("/tasks")
async def list_tasks(
    user_id: str = Query(...),
    session: AsyncSession = Depends(get_session)
):
    tasks = await TaskService.list_tasks(session, user_id)
    return tasks
```

**After (JWT authentication)**:
```python
@router.get("/tasks")
async def list_tasks(
    current_user: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    tasks = await TaskService.list_tasks(session, current_user)
    return tasks
```

### Configuration Updates

**config.py additions**:
```python
JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")

def validate(self):
    """Validate JWT configuration"""
    if not self.JWT_SECRET_KEY:
        raise ValueError("JWT_SECRET_KEY must be set")
    if len(self.JWT_SECRET_KEY) < 32:
        raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
```

**.env.example additions**:
```
# JWT Authentication
JWT_SECRET_KEY=your-secret-key-here-min-32-chars-CHANGE-IN-PRODUCTION
JWT_ALGORITHM=HS256
```

## Dependencies & Prerequisites

**Prerequisites**:
- Existing FastAPI backend (from 1-task-backend feature)
- Protected endpoints that need authentication
- Better Auth frontend issuing JWT tokens

**Dependencies**:
- PyJWT library for token verification
- FastAPI for dependency injection
- Pydantic for configuration validation

**Integration Points**:
- All protected endpoints in `backend/src/routes/`
- Configuration in `backend/src/config.py`
- Exception handlers in `backend/src/main.py`

## Risks & Mitigation

**Risk 1: Secret Key Compromise**
- **Impact**: All tokens can be forged if secret is exposed
- **Mitigation**: Store secret in environment variables only, use strong secrets (32+ chars), rotate secrets periodically
- **Detection**: Monitor for unusual authentication patterns

**Risk 2: Token Expiration Mismatch**
- **Impact**: Frontend and backend disagree on token validity
- **Mitigation**: Use standard exp claim, ensure time synchronization, document token lifetime
- **Detection**: Monitor 401 errors for expired tokens

**Risk 3: Performance Overhead**
- **Impact**: Token verification adds latency to every request
- **Mitigation**: Use efficient HS256 algorithm, async verification, no database lookups
- **Detection**: Monitor p95 latency for authentication

## Next Steps

1. **Phase 0 Complete**: Research documented in research.md
2. **Phase 1 Complete**: Design documented in this plan
3. **Phase 2**: Generate tasks.md with implementation tasks
4. **Phase 3**: Implement authentication module (auth/)
5. **Phase 4**: Integrate with existing endpoints
6. **Phase 5**: Test and validate security
