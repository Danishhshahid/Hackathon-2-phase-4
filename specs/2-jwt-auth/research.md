# Research: JWT Authentication and API Security

**Feature**: 2-jwt-auth
**Date**: 2026-01-16
**Purpose**: Document research findings and technology decisions for JWT authentication

## Research Questions

### Q1: What JWT algorithm should we use?

**Options Evaluated**:
1. **HS256 (HMAC with SHA-256)** - Symmetric algorithm
2. **RS256 (RSA with SHA-256)** - Asymmetric algorithm
3. **ES256 (ECDSA with SHA-256)** - Asymmetric algorithm

**Decision**: HS256 (HMAC with SHA-256)

**Rationale**:
- **Simplicity**: Symmetric algorithm requires only one shared secret between frontend and backend
- **Performance**: HMAC operations are faster than RSA/ECDSA signature verification
- **Use Case Fit**: Frontend and backend are both trusted systems that can securely share a secret
- **Better Auth Compatibility**: Better Auth supports HS256 out of the box

**Alternatives Rejected**:
- **RS256**: Adds complexity of public/private key pair management without security benefit for our use case
- **ES256**: Similar to RS256 but with elliptic curve cryptography - unnecessary complexity

**References**:
- JWT RFC 7519: https://tools.ietf.org/html/rfc7519
- PyJWT Documentation: https://pyjwt.readthedocs.io/

---

### Q2: What claims should be required in JWT tokens?

**Required Claims**:
1. **user_id** (custom claim) - User identifier for authorization
2. **exp** (expiration time) - Token expiration timestamp
3. **iat** (issued at) - Token creation timestamp

**Optional Claims**:
- **sub** (subject) - Could duplicate user_id for standard compliance
- **iss** (issuer) - Could identify Better Auth as issuer
- **aud** (audience) - Could identify backend as intended audience

**Decision**: Require only user_id, exp, and iat

**Rationale**:
- **user_id**: Essential for identifying which user the token represents
- **exp**: Essential for security - prevents token reuse after expiration
- **iat**: Useful for debugging and audit trails
- **Optional claims**: Not required for MVP, can be added later if needed

**Token Structure Example**:
```json
{
  "user_id": "user_123",
  "exp": 1705420800,
  "iat": 1705417200
}
```

---

### Q3: How should we handle authentication in FastAPI?

**Options Evaluated**:
1. **Middleware-based authentication** - Global authentication for all routes
2. **Dependency injection** - Per-endpoint authentication using Depends()
3. **Decorator-based authentication** - Custom decorators for protected routes

**Decision**: Dependency injection using FastAPI Depends()

**Rationale**:
- **Flexibility**: Can apply authentication selectively to endpoints that need it
- **Clarity**: Explicit authentication requirement in endpoint signature
- **FastAPI Native**: Uses FastAPI's built-in dependency injection system
- **Testability**: Easy to mock authentication dependencies in tests
- **Error Handling**: Clear exception handling per endpoint

**Implementation Pattern**:
```python
from fastapi import Depends, Header, HTTPException

async def get_current_user(
    authorization: str = Header(None)
) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authentication token")

    # Extract and verify token
    token = authorization.replace("Bearer ", "")
    user_id = verify_jwt_token(token)
    return user_id

@router.get("/protected")
async def protected_endpoint(
    current_user: str = Depends(get_current_user)
):
    # current_user is automatically injected
    return {"user": current_user}
```

**Alternatives Rejected**:
- **Middleware**: Too global - would require authentication for health checks and public endpoints
- **Decorators**: Not idiomatic FastAPI, harder to integrate with dependency injection

---

### Q4: How should we manage the JWT secret key?

**Options Evaluated**:
1. **Environment variables** - Load from .env file
2. **Configuration files** - Store in config.json or similar
3. **Secret management service** - Use AWS Secrets Manager, HashiCorp Vault, etc.
4. **Hardcoded** - Store directly in code (NEVER DO THIS)

**Decision**: Environment variables with validation

**Rationale**:
- **Security**: Secrets not committed to version control
- **Flexibility**: Different secrets per environment (dev, staging, prod)
- **Simplicity**: No external dependencies or services required
- **12-Factor App**: Follows 12-factor app methodology for configuration

**Implementation**:
```python
# config.py
from pydantic_settings import BaseSettings

class Config(BaseSettings):
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"

    def validate(self):
        if not self.JWT_SECRET_KEY:
            raise ValueError("JWT_SECRET_KEY must be set")
        if len(self.JWT_SECRET_KEY) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")

    class Config:
        env_file = ".env"
```

**Security Best Practices**:
- Minimum 32 characters for secret key
- Use cryptographically random generation
- Rotate secrets periodically
- Never log or expose secrets in error messages
- Use different secrets for dev/staging/prod

---

### Q5: What error responses should authentication failures return?

**HTTP Status Codes**:
- **401 Unauthorized**: Authentication failed (missing, invalid, or expired token)
- **403 Forbidden**: Authentication succeeded but authorization failed (user accessing other user's resource)

**Error Response Format**:
```json
{
  "detail": "Invalid authentication token",
  "error_code": "INVALID_TOKEN"
}
```

**Decision**: Use standard FastAPI HTTPException with clear messages

**Rationale**:
- **Standards Compliance**: 401 and 403 are standard HTTP status codes
- **Client Clarity**: Clear distinction between authentication and authorization failures
- **Security**: Error messages don't expose sensitive details (e.g., "token expired" vs "invalid signature")

**Error Scenarios**:
1. Missing token → 401 "Missing authentication token"
2. Invalid signature → 401 "Invalid authentication token"
3. Expired token → 401 "Authentication token expired"
4. Missing claims → 401 "Invalid token structure"
5. Wrong user → 403 "Access forbidden"

---

## Technology Stack

**Core Libraries**:
- **PyJWT 2.8+**: JWT encoding/decoding and verification
- **FastAPI 0.104+**: Web framework with dependency injection
- **Pydantic 2.5+**: Configuration validation
- **python-dotenv 1.0+**: Environment variable loading

**Why PyJWT**:
- Industry standard Python JWT library
- Active maintenance and security updates
- Supports all common JWT algorithms
- Clear API for token verification
- Good error handling

**Integration with Better Auth**:
- Better Auth (frontend) issues JWT tokens
- Backend verifies tokens using shared secret
- No direct communication between frontend and backend for authentication
- Stateless architecture - backend doesn't call frontend to validate tokens

---

## Security Considerations

**Token Security**:
1. **Secret Management**: Store secrets in environment variables only
2. **Secret Strength**: Minimum 32 characters, cryptographically random
3. **Algorithm Choice**: HS256 provides sufficient security for our use case
4. **Token Expiration**: Enforce expiration checking on every request
5. **Signature Verification**: Always verify signature before trusting token

**Attack Vectors & Mitigations**:
1. **Token Theft**: Mitigated by HTTPS (transport security)
2. **Token Tampering**: Mitigated by signature verification
3. **Token Replay**: Mitigated by expiration times
4. **Secret Exposure**: Mitigated by environment-based secret management
5. **Brute Force**: Mitigated by strong secret keys (32+ chars)

**Not Implemented (Future Considerations)**:
- Token revocation (requires state or blacklist)
- Token refresh mechanism (requires additional endpoints)
- Rate limiting on authentication attempts
- Audit logging of authentication events

---

## Performance Considerations

**Token Verification Performance**:
- HS256 verification: ~0.1-1ms per token
- No database queries required (stateless)
- Async-compatible (non-blocking)
- Minimal memory overhead

**Scalability**:
- Stateless design enables horizontal scaling
- No shared state between backend instances
- No database bottleneck for authentication
- Can handle 1000+ concurrent authentications

**Optimization Strategies**:
- Use async/await throughout
- Avoid unnecessary token re-verification
- Cache configuration (secret key) at startup
- Minimize token size (only required claims)

---

## Testing Strategy

**Unit Tests**:
- JWT verification with valid tokens
- JWT verification with invalid signatures
- JWT verification with expired tokens
- JWT verification with missing claims
- Configuration validation

**Integration Tests**:
- Protected endpoint with valid token
- Protected endpoint without token (401)
- Protected endpoint with invalid token (401)
- Protected endpoint with expired token (401)
- Cross-user access attempt (403)

**Security Tests**:
- Token tampering detection
- Signature verification
- Expiration enforcement
- Secret key validation

---

## Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| JWT Algorithm | HS256 | Simplicity, performance, Better Auth compatibility |
| Required Claims | user_id, exp, iat | Minimal set for authentication and authorization |
| Authentication Pattern | FastAPI Depends() | Flexibility, clarity, testability |
| Secret Management | Environment variables | Security, flexibility, 12-factor compliance |
| Error Responses | 401/403 with clear messages | Standards compliance, client clarity |
| Library | PyJWT 2.8+ | Industry standard, active maintenance |

---

## References

- JWT RFC 7519: https://tools.ietf.org/html/rfc7519
- PyJWT Documentation: https://pyjwt.readthedocs.io/
- FastAPI Security: https://fastapi.tiangolo.com/tutorial/security/
- Better Auth Documentation: https://www.better-auth.com/docs
- OWASP JWT Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
