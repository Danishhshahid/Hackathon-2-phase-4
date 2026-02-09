# Authentication API Contracts

**Feature**: 2-jwt-auth
**Date**: 2026-01-16
**Purpose**: Document authentication requirements and token format

## Authentication Method

**Type**: Bearer Token Authentication
**Standard**: JWT (JSON Web Token)
**Algorithm**: HS256 (HMAC with SHA-256)

## Token Format

### Header

```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

### Payload (Claims)

**Required Claims**:

| Claim | Type | Description | Example |
|-------|------|-------------|---------|
| user_id | string | User identifier | "user_123" |
| exp | integer | Expiration time (Unix timestamp) | 1705420800 |
| iat | integer | Issued at time (Unix timestamp) | 1705417200 |

**Example Payload**:
```json
{
  "user_id": "user_123",
  "exp": 1705420800,
  "iat": 1705417200
}
```

### Complete Token Example

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoidXNlcl8xMjMiLCJleHAiOjE3MDU0MjA4MDAsImlhdCI6MTcwNTQxNzIwMH0.signature_here
```

## HTTP Header Format

**Header Name**: `Authorization`
**Header Value**: `Bearer <token>`

**Example**:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Authentication Flow

### Successful Authentication

```
Client Request:
GET /api/tasks
Authorization: Bearer <valid_token>

Backend Processing:
1. Extract token from Authorization header
2. Verify token signature using shared secret
3. Check token expiration (exp claim)
4. Extract user_id from token payload
5. Inject user_id into endpoint handler

Response:
HTTP/1.1 200 OK
Content-Type: application/json

{
  "tasks": [...]
}
```

### Failed Authentication - Missing Token

```
Client Request:
GET /api/tasks
(No Authorization header)

Backend Processing:
1. Check for Authorization header
2. Header missing → Reject request

Response:
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Missing authentication token"
}
```

### Failed Authentication - Invalid Token

```
Client Request:
GET /api/tasks
Authorization: Bearer invalid.token.here

Backend Processing:
1. Extract token from Authorization header
2. Attempt to verify signature
3. Signature verification fails → Reject request

Response:
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Invalid authentication token"
}
```

### Failed Authentication - Expired Token

```
Client Request:
GET /api/tasks
Authorization: Bearer <expired_token>

Backend Processing:
1. Extract token from Authorization header
2. Verify signature (passes)
3. Check expiration (exp < current_time)
4. Token expired → Reject request

Response:
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Authentication token expired"
}
```

### Failed Authorization - Cross-User Access

```
Client Request:
GET /api/tasks/user_b_task_id
Authorization: Bearer <user_a_token>

Backend Processing:
1. Extract token and verify (passes)
2. Extract user_id = "user_a"
3. Check task ownership
4. Task belongs to "user_b" → Reject request

Response:
HTTP/1.1 403 Forbidden
Content-Type: application/json

{
  "detail": "Access forbidden"
}
```

## Error Responses

### 401 Unauthorized

**When**: Authentication fails (missing, invalid, or expired token)

**Response Format**:
```json
{
  "detail": "<error_message>"
}
```

**Possible Messages**:
- "Missing authentication token"
- "Invalid authentication token"
- "Authentication token expired"
- "Invalid token structure"
- "Malformed Authorization header"

### 403 Forbidden

**When**: Authentication succeeds but authorization fails (user accessing other user's resource)

**Response Format**:
```json
{
  "detail": "Access forbidden"
}
```

## Token Lifecycle

### Token Issuance (Frontend - Better Auth)

1. User logs in via Better Auth
2. Better Auth validates credentials
3. Better Auth generates JWT token with:
   - user_id claim (from user record)
   - exp claim (current_time + token_lifetime)
   - iat claim (current_time)
4. Better Auth signs token with shared secret
5. Better Auth returns token to frontend
6. Frontend stores token (e.g., localStorage, cookie)

### Token Usage (Frontend → Backend)

1. Frontend includes token in Authorization header
2. Backend verifies token signature
3. Backend checks token expiration
4. Backend extracts user_id
5. Backend processes request with authenticated user_id

### Token Expiration

- Tokens have a finite lifetime (e.g., 1 hour)
- Expired tokens are rejected with 401 Unauthorized
- Frontend must obtain new token when current token expires
- Backend does not refresh tokens (handled by frontend/Better Auth)

## Security Requirements

### Backend Requirements

1. **Signature Verification**: MUST verify token signature on every request
2. **Expiration Checking**: MUST check exp claim on every request
3. **Claim Validation**: MUST validate presence of required claims (user_id, exp, iat)
4. **Secret Protection**: MUST load secret from environment variables only
5. **Error Handling**: MUST NOT expose sensitive details in error messages
6. **HTTPS**: SHOULD use HTTPS in production to protect tokens in transit

### Frontend Requirements (Better Auth)

1. **Secret Sharing**: MUST use the same secret key as backend
2. **Token Lifetime**: SHOULD set reasonable expiration times (e.g., 1 hour)
3. **Secure Storage**: SHOULD store tokens securely (httpOnly cookies preferred)
4. **Token Transmission**: MUST include token in Authorization header with Bearer scheme
5. **Error Handling**: SHOULD handle 401 responses by prompting re-authentication

## Integration Checklist

### Backend Integration

- [ ] Install PyJWT library
- [ ] Configure JWT_SECRET_KEY in environment
- [ ] Implement JWT verification function
- [ ] Create authentication dependency (get_current_user)
- [ ] Apply dependency to all protected endpoints
- [ ] Register authentication exception handlers
- [ ] Test with valid tokens (200 OK)
- [ ] Test with missing tokens (401 Unauthorized)
- [ ] Test with invalid tokens (401 Unauthorized)
- [ ] Test with expired tokens (401 Unauthorized)
- [ ] Test cross-user access (403 Forbidden)

### Frontend Integration (Better Auth)

- [ ] Configure Better Auth with JWT support
- [ ] Set JWT_SECRET_KEY (same as backend)
- [ ] Configure token expiration time
- [ ] Include user_id in token payload
- [ ] Include exp and iat claims
- [ ] Store tokens securely
- [ ] Include tokens in API requests (Authorization header)
- [ ] Handle 401 responses (re-authenticate)
- [ ] Handle 403 responses (show access denied)

## Testing Examples

### Generate Test Token (Python)

```python
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

payload = {
    "user_id": "test_user_123",
    "exp": datetime.utcnow() + timedelta(hours=1),
    "iat": datetime.utcnow()
}

token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
print(f"Token: {token}")
```

### Verify Token (Python)

```python
import jwt

SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user_id = payload["user_id"]
    print(f"Valid token for user: {user_id}")
except jwt.ExpiredSignatureError:
    print("Token expired")
except jwt.InvalidTokenError:
    print("Invalid token")
```

### cURL Examples

**Valid Token**:
```bash
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Missing Token**:
```bash
curl -X GET "http://localhost:8000/tasks"
```

**Invalid Token**:
```bash
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer invalid.token.here"
```

## Performance Expectations

- Token verification: <1ms per request
- Authentication overhead: <5% of total request time
- Concurrent authentications: 1000+ per second
- Memory overhead: <1MB per 1000 tokens

## Monitoring & Observability

**Metrics to Track**:
- Authentication success rate
- Authentication failure rate (by error type)
- Token verification latency (p50, p95, p99)
- 401 error rate
- 403 error rate

**Alerts to Configure**:
- High 401 error rate (possible attack or misconfiguration)
- High token verification latency (performance issue)
- Sudden spike in authentication failures (possible secret mismatch)

## References

- JWT RFC 7519: https://tools.ietf.org/html/rfc7519
- Bearer Token RFC 6750: https://tools.ietf.org/html/rfc6750
- PyJWT Documentation: https://pyjwt.readthedocs.io/
- Better Auth Documentation: https://www.better-auth.com/docs
