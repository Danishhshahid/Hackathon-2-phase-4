---

description: "Task list for Core Task Management Backend implementation"
---

# Tasks: Core Task Management Backend

**Input**: Design documents from `/specs/1-task-backend/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, contracts/openapi.yaml

**Tests**: Tests are NOT included in this implementation (not requested in specification)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single backend service**: `backend/src/`, `backend/tests/` at repository root
- All paths shown below use this structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure (backend/src/models, backend/src/routes, backend/src/services, backend/tests)
- [x] T002 Initialize Python project with requirements.txt (FastAPI 0.104.1, SQLModel 0.0.14, uvicorn 0.24.0, asyncpg 0.29.0, pydantic 2.5.0, python-dotenv 1.0.0)
- [x] T003 [P] Create .env.example file in backend/ with DATABASE_URL, ENVIRONMENT, LOG_LEVEL, CORS_ORIGINS placeholders
- [x] T004 [P] Create backend/README.md with setup instructions from quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create backend/src/config.py with environment variable loading (DATABASE_URL, ENVIRONMENT, LOG_LEVEL, CORS_ORIGINS, MAX_CONNECTIONS)
- [x] T006 Create backend/src/database.py with async database engine, session factory, and connection pooling (pool_size=10, max_overflow=20)
- [x] T007 Create database initialization function in backend/src/database.py for creating tables
- [x] T008 Create backend/src/models/__init__.py to export models
- [x] T009 Create backend/src/routes/__init__.py to export routers
- [x] T010 Create backend/src/services/__init__.py to export services
- [x] T011 Create backend/src/main.py with FastAPI app initialization, CORS middleware, and health check endpoint
- [X] T012 Execute database migration SQL from data-model.md to create tasks table with indexes and triggers in Neon PostgreSQL

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and List Tasks (Priority: P1) 🎯 MVP

**Goal**: Enable users to create new tasks and view all their existing tasks

**Independent Test**: Create multiple tasks via POST /tasks and retrieve via GET /tasks, verify only user's own tasks returned and data persisted correctly

### Implementation for User Story 1

- [x] T013 [P] [US1] Create Task SQLModel in backend/src/models/task.py with all fields (id, user_id, title, description, is_completed, created_at, updated_at)
- [x] T014 [P] [US1] Create TaskCreate request model in backend/src/models/task.py with validation (title 1-200 chars, description 0-1000 chars)
- [x] T015 [P] [US1] Create TaskResponse response model in backend/src/models/task.py with all fields
- [x] T016 [US1] Create TaskService class in backend/src/services/task_service.py with create_task method (accepts user_id, TaskCreate, returns Task)
- [x] T017 [US1] Add list_tasks method to TaskService in backend/src/services/task_service.py (filters by user_id, orders by created_at DESC)
- [x] T018 [US1] Add get_task_by_id method to TaskService in backend/src/services/task_service.py (filters by task_id and user_id)
- [x] T019 [US1] Create APIRouter in backend/src/routes/tasks.py and register with FastAPI app in main.py
- [x] T020 [US1] Implement POST /tasks endpoint in backend/src/routes/tasks.py (accepts user_id query param, TaskCreate body, returns 201 with TaskResponse)
- [x] T021 [US1] Implement GET /tasks endpoint in backend/src/routes/tasks.py (accepts user_id query param, returns 200 with list of TaskResponse)
- [x] T022 [US1] Implement GET /tasks/{task_id} endpoint in backend/src/routes/tasks.py (accepts user_id query param, returns 200 with TaskResponse or 404)
- [x] T023 [US1] Add input validation error handling in backend/src/routes/tasks.py (return 400 with error details for invalid data)
- [x] T024 [US1] Add database error handling in backend/src/routes/tasks.py (return 500 with error message for database failures)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Update and Complete Tasks (Priority: P2)

**Goal**: Enable users to update task details and toggle completion status

**Independent Test**: Create a task, update its title/description via PUT, toggle completion via PATCH, verify changes persist and ownership enforced

### Implementation for User Story 2

- [x] T025 [P] [US2] Create TaskUpdate request model in backend/src/models/task.py with optional fields (title, description)
- [x] T026 [US2] Add update_task method to TaskService in backend/src/services/task_service.py (accepts task_id, user_id, TaskUpdate, returns updated Task or None)
- [x] T027 [US2] Add toggle_completion method to TaskService in backend/src/services/task_service.py (accepts task_id, user_id, toggles is_completed, returns updated Task or None)
- [x] T028 [US2] Implement PUT /tasks/{task_id} endpoint in backend/src/routes/tasks.py (accepts user_id query param, TaskUpdate body, returns 200 with TaskResponse or 404)
- [x] T029 [US2] Implement PATCH /tasks/{task_id}/complete endpoint in backend/src/routes/tasks.py (accepts user_id query param, returns 200 with TaskResponse or 404)
- [x] T030 [US2] Add ownership validation in update endpoints (return 404 if task not found or not owned by user)
- [x] T031 [US2] Update updated_at timestamp in update_task and toggle_completion methods in backend/src/services/task_service.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Delete Tasks (Priority: P3)

**Goal**: Enable users to permanently delete tasks

**Independent Test**: Create a task, delete it via DELETE, verify it no longer appears in task list and cannot be retrieved

### Implementation for User Story 3

- [x] T032 [US3] Add delete_task method to TaskService in backend/src/services/task_service.py (accepts task_id, user_id, returns True if deleted or False if not found)
- [x] T033 [US3] Implement DELETE /tasks/{task_id} endpoint in backend/src/routes/tasks.py (accepts user_id query param, returns 200 with success message or 404)
- [x] T034 [US3] Add ownership validation in delete endpoint (return 404 if task not found or not owned by user)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T035 [P] Add comprehensive error messages for all validation failures in backend/src/routes/tasks.py
- [x] T036 [P] Add logging for all task operations in backend/src/services/task_service.py (create, update, delete, list)
- [x] T037 [P] Update backend/README.md with API usage examples from quickstart.md
- [X] T038 Verify all endpoints return correct HTTP status codes (200, 201, 400, 404, 500) per OpenAPI specification
- [X] T039 Test API with multiple concurrent requests to verify connection pooling and user isolation
- [X] T040 Run manual validation using quickstart.md test scenarios with different user_ids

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
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Reuses Task model from US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Reuses Task model from US1 but independently testable

### Within Each User Story

- Models before services (T013-T015 before T016-T018 for US1)
- Services before routes (T016-T018 before T019-T024 for US1)
- Core implementation before error handling (T020-T022 before T023-T024 for US1)
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004)
- Models within a story marked [P] can run in parallel (T013, T014, T015 for US1)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Polish tasks marked [P] can run in parallel (T035, T036, T037)

---

## Parallel Example: User Story 1

```bash
# Launch all models for User Story 1 together:
Task T013: "Create Task SQLModel in backend/src/models/task.py"
Task T014: "Create TaskCreate request model in backend/src/models/task.py"
Task T015: "Create TaskResponse response model in backend/src/models/task.py"

# Then launch all service methods together:
Task T016: "Create TaskService class with create_task method"
Task T017: "Add list_tasks method to TaskService"
Task T018: "Add get_task_by_id method to TaskService"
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
   - Developer A: User Story 1 (T013-T024)
   - Developer B: User Story 2 (T025-T031)
   - Developer C: User Story 3 (T032-T034)
3. Stories complete and integrate independently

---

## Phase 7: JWT Authentication Integration (Security Enhancement)

**Purpose**: Replace query parameter-based user identification with JWT token authentication per ADR-002

**⚠️ CRITICAL**: This phase modifies all existing endpoints to enforce JWT authentication per Constitution Principle VI

**Goal**: Implement stateless JWT-based authentication that verifies user identity from tokens issued by Better Auth

**Independent Test**: Attempt API requests without JWT (expect 401), with invalid JWT (expect 401), with valid JWT for different users (expect proper isolation)

### Implementation for JWT Authentication

- [X] T041 [P] Install PyJWT library (add `PyJWT>=2.8.0` to backend/requirements.txt)
- [X] T042 [P] Add JWT_SECRET_KEY to backend/src/config.py from environment variables with validation
- [X] T043 [P] Add JWT_ALGORITHM (default: HS256) to backend/src/config.py
- [X] T044 Create backend/src/auth/__init__.py to export authentication utilities
- [X] T045 Create JWT verification function in backend/src/auth/jwt_utils.py (decode token, verify signature, check expiry, extract user_id)
- [X] T046 Create authentication dependency in backend/src/auth/dependencies.py using FastAPI Depends (extract Bearer token from Authorization header, verify JWT, return user_id)
- [X] T047 Add 401 Unauthorized exception handler in backend/src/auth/dependencies.py for missing/invalid tokens
- [X] T048 Add 403 Forbidden exception handler in backend/src/auth/dependencies.py for authorization failures
- [X] T049 Update POST /tasks endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T050 Update GET /tasks endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T051 Update GET /tasks/{task_id} endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T052 Update PUT /tasks/{task_id} endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T053 Update PATCH /tasks/{task_id}/complete endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T054 Update DELETE /tasks/{task_id} endpoint in backend/src/routes/tasks.py to use JWT authentication dependency (remove user_id query param, inject authenticated user_id)
- [X] T055 Update OpenAPI schema in backend/src/routes/tasks.py to document Bearer token authentication requirement
- [X] T056 Update contracts/openapi.yaml to add securitySchemes for Bearer JWT and apply security to all endpoints
- [X] T057 Add JWT_SECRET_KEY to backend/.env.example with placeholder value and security warning
- [X] T058 Update backend/README.md with JWT authentication setup instructions and token format examples
- [X] T059 Test all endpoints with missing Authorization header (expect 401 Unauthorized)
- [X] T060 Test all endpoints with invalid JWT token (expect 401 Unauthorized)
- [X] T061 Test all endpoints with expired JWT token (expect 401 Unauthorized)
- [X] T062 Test all endpoints with valid JWT token (expect successful operation)
- [X] T063 Test cross-user access with valid JWT tokens for different users (expect proper isolation, no data leakage)
- [X] T064 Verify JWT secret is loaded from environment variables only (no hardcoded secrets)

**Checkpoint**: All endpoints now enforce JWT authentication per Constitution Principle VI

---

## Phase 8: Authentication Documentation & Validation

**Purpose**: Document authentication integration and validate security compliance

- [X] T065 [P] Create ADR-002 implementation notes in specs/1-task-backend/adr/002-jwt-authentication.md documenting actual implementation details
- [X] T066 [P] Update quickstart.md with JWT token generation examples for testing
- [X] T067 [P] Document JWT payload structure (required claims: user_id, exp, iat) in backend/README.md
- [X] T068 Validate Constitution Principle VI compliance: All protected endpoints require valid JWT
- [X] T069 Validate Constitution Principle VI compliance: User identity derived exclusively from verified tokens
- [X] T070 Validate Constitution Principle VI compliance: Authentication enforced before business logic
- [X] T071 Validate Constitution Principle VI compliance: Proper HTTP status codes (401, 403) returned
- [X] T072 Validate Constitution Principle VI compliance: No authentication logic duplication across endpoints
- [X] T073 Run security validation: Attempt to bypass authentication with crafted requests
- [X] T074 Run security validation: Verify JWT signature verification prevents token tampering
- [X] T075 Run security validation: Confirm expired tokens are rejected
- [X] T076 Final integration test: Complete task workflow with JWT authentication (create, list, update, complete, delete)

**Checkpoint**: JWT authentication fully integrated, documented, and validated

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Tests are NOT included (not requested in specification)
- Follow incremental implementation approach per ADR-001
- Verify user ownership enforcement at every database query
- Use async/await throughout for serverless optimization
- **JWT Authentication**: All endpoints now require Bearer token authentication per ADR-002 and Constitution Principle VI
- **Security**: JWT secret MUST be stored in environment variables only (never hardcoded)
