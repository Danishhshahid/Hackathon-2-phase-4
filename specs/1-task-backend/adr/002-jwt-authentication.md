# ADR-002: Stateless JWT-Based Authentication Integration

## Status
Accepted

## Context
We need to decide how authentication will be enforced across a
Next.js frontend and a FastAPI backend.
Two approaches exist: session-based authentication with shared state
vs stateless token-based authentication using JWTs.

## Decision
We will use stateless JWT-based authentication issued by Better Auth
and verified by the FastAPI backend.

## Alternatives Considered
1. **Session-based authentication**: Backend validates sessions stored
   by the frontend or a shared database
   - Pro: Simple conceptual model
   - Con: Requires shared state and cross-service dependency

2. **JWT-based authentication**: Frontend issues signed tokens that the
   backend verifies independently
   - Pro: Stateless, scalable, and service-independent
   - Con: Requires careful token validation and secret management

## Rationale
JWT-based authentication allows the backend to verify user identity
without calling the frontend or sharing session storage. This fits
serverless and scalable architectures and aligns with FastAPI's
stateless design philosophy.

## Consequences
- Positive: Backend remains stateless and horizontally scalable
- Positive: Clear user identity available on every request
- Negative: Token revocation is non-trivial
- Constraint: Frontend and backend must share and protect the same secret key
