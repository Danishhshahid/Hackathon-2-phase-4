# Quickstart: JWT Authentication Setup and Testing

**Feature**: 2-jwt-auth
**Date**: 2026-01-16
**Purpose**: Guide for setting up and testing JWT authentication

## Prerequisites

- Python 3.11+ installed
- Existing FastAPI backend from 1-task-backend feature
- Better Auth frontend configured to issue JWT tokens
- Access to environment configuration

## Setup Instructions

### Step 1: Install Dependencies

```bash
cd backend
pip install PyJWT>=2.8.0
```

Update `requirements.txt`:
```
PyJWT>=2.8.0
```

### Step 2: Configure JWT Secret

Generate a secure secret key (32+ characters):
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Add to `backend/.env`:
```env
JWT_SECRET_KEY=your-generated-secret-key-here
JWT_ALGORITHM=HS256
```

**IMPORTANT**: Use the SAME secret key in your Better Auth frontend configuration.

### Step 3: Update Configuration

Add JWT configuration to `backend/src/config.py`:
```python
from pydantic_settings import BaseSettings
from pydantic import Field

class Config(BaseSettings):
    # ... existing config ...

    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")

    def validate(self):
        """Validate configuration"""
        # ... existing validation ...

        if not self.JWT_SECRET_KEY:
            raise ValueError("JWT_SECRET_KEY must be set")
        if len(self.JWT_SECRET_KEY) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
```

### Step 4: Create Authentication Module

Create `backend/src/auth/` directory structure:
```bash
mkdir -p backend/src/auth
touch backend/src/auth/__init__.py
touch backend/src/auth/jwt_utils.py
touch backend/src/auth/dependencies.py
touch backend/src/auth/exceptions.py
```

### Step 5: Implement JWT Verification

See implementation details in `plan.md` Phase 1 section.

### Step 6: Apply Authentication to Endpoints

Update protected endpoints to use authentication dependency:
```python
from fastapi import Depends
from ..auth.dependencies import get_current_user

@router.get("/tasks")
async def list_tasks(
    current_user: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    tasks = await TaskService.list_tasks(session, current_user)
    return tasks
```

## Testing Guide

### Generate Test JWT Token

For testing purposes, generate a JWT token using Python:

```python
import jwt
from datetime import datetime, timedelta

# Use the same secret as in your .env file
SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

# Create token payload
payload = {
    "user_id": "test_user_123",
    "exp": datetime.utcnow() + timedelta(hours=1),
    "iat": datetime.utcnow()
}

# Generate token
token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
print(f"Test Token: {token}")
```

### Test Scenarios

#### Scenario 1: Valid Token (Success)

```bash
# Request with valid token
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# Expected: 200 OK with task list
```

#### Scenario 2: Missing Token (401 Unauthorized)

```bash
# Request without token
curl -X GET "http://localhost:8000/tasks"

# Expected: 401 Unauthorized
# Response: {"detail": "Missing authentication token"}
```

#### Scenario 3: Invalid Token (401 Unauthorized)

```bash
# Request with invalid token
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer invalid.token.here"

# Expected: 401 Unauthorized
# Response: {"detail": "Invalid authentication token"}
```

#### Scenario 4: Expired Token (401 Unauthorized)

Generate an expired token:
```python
payload = {
    "user_id": "test_user_123",
    "exp": datetime.utcnow() - timedelta(hours=1),  # Already expired
    "iat": datetime.utcnow() - timedelta(hours=2)
}
token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
```

```bash
# Request with expired token
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer EXPIRED_TOKEN_HERE"

# Expected: 401 Unauthorized
# Response: {"detail": "Authentication token expired"}
```

#### Scenario 5: Cross-User Access (403 Forbidden)

```bash
# User A's token trying to access User B's task
curl -X GET "http://localhost:8000/tasks/user-b-task-id" \
  -H "Authorization: Bearer USER_A_TOKEN"

# Expected: 403 Forbidden
# Response: {"detail": "Access forbidden"}
```

### Integration Testing with Better Auth

1. **Frontend Login**: User logs in via Better Auth frontend
2. **Token Issuance**: Better Auth issues JWT token to frontend
3. **API Request**: Frontend includes token in Authorization header
4. **Backend Verification**: Backend verifies token and extracts user_id
5. **Resource Access**: User accesses their protected resources

### Automated Testing

Run pytest tests:
```bash
cd backend
pytest tests/test_jwt_utils.py -v
pytest tests/test_auth_dependencies.py -v
```

## Troubleshooting

### Issue: "JWT_SECRET_KEY must be set"

**Cause**: Environment variable not loaded
**Solution**:
1. Check `.env` file exists in `backend/` directory
2. Verify `JWT_SECRET_KEY` is set in `.env`
3. Restart the server to reload environment variables

### Issue: "Invalid authentication token"

**Cause**: Token signature mismatch
**Solution**:
1. Verify frontend and backend use the SAME secret key
2. Check JWT_ALGORITHM matches (HS256)
3. Ensure token is not corrupted during transmission

### Issue: "Authentication token expired"

**Cause**: Token expiration time has passed
**Solution**:
1. Generate a new token with future expiration
2. Check system clocks are synchronized
3. Verify token lifetime is appropriate (e.g., 1 hour)

### Issue: "Missing authentication token"

**Cause**: Authorization header not included or malformed
**Solution**:
1. Include `Authorization: Bearer <token>` header
2. Ensure "Bearer " prefix is present
3. Check for extra spaces or formatting issues

## Security Checklist

- [ ] JWT_SECRET_KEY is at least 32 characters
- [ ] JWT_SECRET_KEY is stored in environment variables (not hardcoded)
- [ ] Different secrets used for dev/staging/prod environments
- [ ] HTTPS enabled in production (protects tokens in transit)
- [ ] Token expiration times are reasonable (e.g., 1 hour)
- [ ] Error messages don't expose sensitive details
- [ ] All protected endpoints use authentication dependency
- [ ] Cross-user access attempts are rejected with 403

## Performance Benchmarks

Expected performance metrics:
- Token verification: <1ms per request
- Authentication overhead: <5% of total request time
- Concurrent authentications: 1000+ per second
- Memory overhead: <1MB per 1000 tokens

## Next Steps

1. ✅ Setup complete - JWT authentication configured
2. ✅ Testing complete - All scenarios validated
3. → Integrate with all protected endpoints
4. → Deploy to staging environment
5. → Coordinate with frontend team on token format
6. → Monitor authentication metrics in production
