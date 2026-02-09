---
id: 2
title: Add authentication security principles
stage: constitution
date: 2026-01-16
surface: agent
model: claude-haiku-4-5
feature: none
branch: 1-task-backend
user: system
command: /sp.constitution
labels: ["authentication", "security", "jwt", "better-auth", "api-security"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A (documentation update)
---

## Prompt

```text
/sp.constitution

Project: Authentication and API Security (Better Auth + FastAPI JWT)

Core principles:
- Strong identity verification across frontend and backend
- Least-privilege access to protected resources
- Stateless and scalable authentication design
- Clear separation of authentication and business logic
- Defense against unauthorized and cross-user access

Key standards:
- All protected API endpoints must require a valid JWT
- JWT signature and expiry must be verified on every request
- User identity must be derived exclusively from the token
- User ID in the request path must match the authenticated user
- Authentication failures must return proper HTTP status codes
- Secrets must be managed via environment variables only
- No authentication logic duplicated across services

Constraints:
- Authentication library: Better Auth (Next.js frontend)
- Token type: JSON Web Token (JWT)
- Backend framework: FastAPI (Python)
- Shared secret for JWT signing and verification
- Stateless backend (no session storage)
- No direct backend dependency on frontend services

Success criteria:
- All API requests without valid JWT receive 401 Unauthorized
- Authenticated users can access only their own tasks
- JWT expiry and invalid tokens are correctly rejected
- No cross-user data access is possible
- Authentication layer integrates cleanly with existing APIs
```

## Response snapshot

Constitution updated from version 1.0.0 to 1.1.0 (MINOR version bump).

**Added Principle VI: Strong Identity Verification and API Security**
- All protected API endpoints MUST require valid JWT authentication
- User identity MUST be derived exclusively from verified JWT tokens
- Authentication and authorization MUST be enforced before business logic
- Stateless authentication design MUST be maintained
- Defense against unauthorized and cross-user access is non-negotiable

**Updated Technical Constraints:**
- Added Better Auth (Next.js frontend) as authentication library
- Added JWT as token type with verification requirements
- Added shared secret requirement from environment variables
- Added stateless backend constraint (no session storage)
- Added service independence constraint

**Updated Development Standards:**
- Added 8 new authentication and security standards (items 8-15)
- JWT verification before request processing
- Identity derivation exclusively from verified tokens
- Authorization enforcement (user ID matching)
- Proper HTTP status codes (401 Unauthorized, 403 Forbidden)
- Secret management via environment variables only
- Authentication separation using dependency injection/middleware
- No authentication logic duplication

## Outcome

- ✅ Impact: Constitution amended with authentication and API security principle; version incremented to 1.1.0
- 🧪 Tests: N/A (documentation update)
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: Review existing specs/plans for authentication compliance; implement JWT authentication middleware
- 🧠 Reflection: MINOR version bump appropriate as new principle added without breaking existing principles; authentication standards align with Better Auth + FastAPI JWT architecture

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual review - PASS (all placeholders filled, principles declarative and testable)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement JWT authentication middleware following new constitutional standards
