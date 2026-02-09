---

description: "Task list for JWT Authentication and API Security implementation"
---

# Tasks: JWT Authentication and API Security

**Input**: Design documents from `/specs/2-jwt-auth/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, contracts/authentication.md

**Tests**: Tests are NOT included in this implementation (not requested in specification)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend integration**: `backend/src/`, `backend/tests/` (integrates with existing task backend)
- All paths shown below use this structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and authentication module structure

- [x] T001 Create authentication module directory structure (backend/src/auth/ with __init__.py, jwt_utils.py, dependencies.py, exceptions.py)
- [x] T002 [P] Install PyJWT library (add `PyJWT>=2.8.0` to backend/requirements.txt)
- [x] T003 [P] Add JWT configuration to backend/.env.example (JWT_SECRET_KEY placeholder with security warning, JWT_ALGORITHM=HS256)
- [x] T004 [P] Update backend/README.md with JWT authentication setup section referencing quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core authentication infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Add JWT configuration fields to backend/src/config.py (JWT_SECRET_KEY, JWT_ALGORITHM with validation for minimum 32 chars)
- [x] T006 Create authentication exception classes in backend/src/auth/exceptions.py (AuthenticationError, InvalidTokenError, MissingTokenError, ExpiredTokenError)
- [x] T007 Create JWT verification function in backend/src/auth/jwt_utils.py (verify_jwt_token: decode token, verify signature, check expiration, extract claims)
- [x] T008 Create authentication dependency in backend/src/auth/dependencies.py (get_current_user: extract Bearer token from Authorization header, verify JWT, return user_id)
- [x] T009 Register authentication exception handlers in backend/src/main.py (401 for auth failures, 403 for authorization failures)
- [x] T010 Export authentication utilities in backend/src/auth/__init__.py (get_current_user, verify_jwt_token, exception classes)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Verify Valid Authentication Tokens (Priority: P1) 🎯 MVP

**Goal**: Enable backend to verify valid JWT tokens and extract user identity

**Independent Test**: Make API requests with valid JWT tokens and verify that user identity is correctly extracted and access is granted

### Implementation for User Story 1

- [x] T011 [P] [US1] Add token signature verification logic in backend/src/auth/jwt_utils.py (use PyJWT decode with secret and HS256 algorithm)
- [x] T012 [P] [US1] Add expiration checking logic in backend/src/auth/jwt_utils.py (verify exp claim against current time)
- [x] T013 [P] [US1] Add user_id extraction logic in backend/src/auth/jwt_utils.py (extract user_id from verified token payload)
- [x] T014 [US1] Implement Bearer token extraction in backend/src/auth/dependencies.py (parse Authorization header, extract token after "Bearer ")
- [x] T015 [US1] Implement get_current_user dependency in backend/src/auth/dependencies.py (call verify_jwt_token, handle exceptions, return user_id)
- [x] T016 [US1] Add success response handling in backend/src/auth/dependencies.py (return extracted user_id for injection into endpoints)
- [x] T017 [US1] Create test token generation script in backend/tests/generate_test_token.py (for manual testing with valid tokens)
- [X] T018 [US1] Test authentication with valid token on existing /health endpoint (verify token verification works end-to-end)

**Checkpoint**: At this point, User Story 1 should be fully functional - valid tokens are verified and user identity extracted

---

## Phase 4: User Story 2 - Reject Invalid and Expired Tokens (Priority: P2)

**Goal**: Ensure backend rejects missing, invalid, expired, and tampered tokens with appropriate error responses

**Independent Test**: Attempt API requests with missing, invalid, expired, and tampered tokens, verify all are rejected with 401 Unauthorized

### Implementation for User Story 2

- [x] T019 [P] [US2] Add missing token handling in backend/src/auth/dependencies.py (raise MissingTokenError with 401 when Authorization header absent)
- [x] T020 [P] [US2] Add invalid signature handling in backend/src/auth/jwt_utils.py (catch PyJWT InvalidSignatureError, raise InvalidTokenError)
- [x] T021 [P] [US2] Add expired token handling in backend/src/auth/jwt_utils.py (catch PyJWT ExpiredSignatureError, raise ExpiredTokenError)
- [x] T022 [P] [US2] Add missing claims handling in backend/src/auth/jwt_utils.py (validate user_id, exp, iat claims present, raise InvalidTokenError if missing)
- [x] T023 [US2] Add malformed header handling in backend/src/auth/dependencies.py (validate "Bearer " prefix, raise MissingTokenError if malformed)
- [x] T024 [US2] Implement 401 exception handler in backend/src/main.py (convert authentication exceptions to HTTPException with 401 status)
- [x] T025 [US2] Add error message formatting in backend/src/auth/exceptions.py (clear messages without exposing sensitive details)
- [X] T026 [US2] Test authentication with missing token (verify 401 Unauthorized response)
- [X] T027 [US2] Test authentication with invalid signature (verify 401 Unauthorized response)
- [X] T028 [US2] Test authentication with expired token (verify 401 Unauthorized response)
- [X] T029 [US2] Test authentication with missing claims (verify 401 Unauthorized response)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - valid tokens accepted, invalid tokens rejected

---

## Phase 5: User Story 3 - Enforce Authentication on All Protected Endpoints (Priority: P3)

**Goal**: Apply authentication consistently across all protected endpoints in the existing task backend

**Independent Test**: Attempt to access each protected endpoint without authentication, verify all consistently reject with 401 Unauthorized

### Implementation for User Story 3

- [x] T030 [US3] Update POST /tasks endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T031 [US3] Update GET /tasks endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T032 [US3] Update GET /tasks/{task_id} endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T033 [US3] Update PUT /tasks/{task_id} endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T034 [US3] Update PATCH /tasks/{task_id}/complete endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T035 [US3] Update DELETE /tasks/{task_id} endpoint in backend/src/routes/tasks.py (replace user_id query param with current_user dependency from get_current_user)
- [x] T036 [US3] Add 403 Forbidden handling for cross-user access attempts in backend/src/routes/tasks.py (when authenticated user tries to access another user's task)
- [X] T037 [US3] Update OpenAPI documentation in backend/src/routes/tasks.py (document Bearer token authentication requirement, remove user_id query param)
- [X] T038 [US3] Test all endpoints with valid authentication (verify 200/201 responses with correct data)
- [X] T039 [US3] Test all endpoints without authentication (verify 401 Unauthorized responses)
- [X] T040 [US3] Test cross-user access with valid tokens (verify 403 Forbidden responses)

**Checkpoint**: All user stories should now be independently functional - authentication enforced consistently

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, validation, and security hardening

- [X] T041 [P] Update contracts/authentication.md with actual implementation details (token format, error responses, integration examples)
- [X] T042 [P] Update quickstart.md with tested token generation examples and troubleshooting guide
- [X] T043 [P] Add security validation checklist to backend/README.md (secret length, HTTPS requirement, error message safety)
- [X] T044 [P] Document JWT payload structure in backend/src/auth/jwt_utils.py (required claims, validation rules)
- [X] T045 Validate Constitution Principle VI compliance (all protected endpoints require JWT, user identity from tokens only, auth before business logic)
- [X] T046 Validate error responses match specification (401 for auth failures, 403 for authorization failures, clear messages)
- [X] T047 Validate JWT secret is loaded from environment only (no hardcoded secrets in code)
- [X] T048 Run security validation tests (attempt bypass with crafted requests, verify signature verification prevents tampering)
- [X] T049 Run performance validation (measure token verification latency, verify <50ms target)
- [X] T050 Final integration test (complete task workflow with JWT authentication: create, list, update, complete, delete)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Applies US1+US2 to all endpoints

### Within Each User Story

- JWT utilities before dependencies (T011-T013 before T014-T016 for US1)
- Dependencies before endpoint integration (T014-T016 before T030-T037 for US3)
- Core implementation before error handling (T011-T013 before T019-T022 for US2)
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T002, T003, T004)
- JWT verification components marked [P] can run in parallel (T011, T012, T013 for US1)
- Error handling components marked [P] can run in parallel (T019, T020, T021, T022 for US2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Polish tasks marked [P] can run in parallel (T041, T042, T043, T044)

---

## Parallel Example: User Story 1

```bash
# Launch all JWT verification components for User Story 1 together:
Task T011: "Add token signature verification logic in backend/src/auth/jwt_utils.py"
Task T012: "Add expiration checking logic in backend/src/auth/jwt_utils.py"
Task T013: "Add user_id extraction logic in backend/src/auth/jwt_utils.py"

# Then launch dependency implementation:
Task T014: "Implement Bearer token extraction in backend/src/auth/dependencies.py"
Task T015: "Implement get_current_user dependency in backend/src/auth/dependencies.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently using quickstart.md scenarios
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (T011-T018)
   - Developer B: User Story 2 (T019-T029)
   - Developer C: User Story 3 (T030-T040)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Tests are NOT included (not requested in specification)
- Follow incremental implementation approach per ADR-002
- Use async/await throughout for serverless optimization
- **JWT Authentication**: All endpoints require Bearer token authentication per ADR-002 and Constitution Principle VI
- **Security**: JWT secret MUST be stored in environment variables only (never hardcoded)
- **Integration**: This feature integrates with existing 1-task-backend feature by adding auth/ module
