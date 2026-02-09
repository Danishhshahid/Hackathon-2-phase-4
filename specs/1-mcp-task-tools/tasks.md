---
description: "Task list for MCP Server and Task Tools implementation"
---

# Tasks: MCP Server and Task Tools (Official MCP SDK)

**Input**: Design documents from `/specs/1-mcp-task-tools/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend project structure in `backend/` per implementation plan
- [X] T002 Initialize Python 3.11 project with Official MCP SDK, FastAPI, SQLModel, and Neon PostgreSQL driver dependencies in `backend/requirements.txt`
- [X] T003 [P] Configure linting (flake8, black) and formatting tools in `backend/pyproject.toml`
- [X] T004 [P] Setup development environment configuration in `backend/.env.example`
- [X] T005 Set up database connection configuration in `backend/src/config.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Foundational tasks for the MCP server and task tools:

- [X] T006 Setup database models framework and base configuration in `backend/src/database.py`
- [X] T007 [P] Implement JWT-based authentication middleware using Better Auth in `backend/src/api/deps.py`
- [X] T008 [P] Setup API routing and main application structure in `backend/src/main.py`
- [X] T009 Create base database models (User, Task, MCPToolInvocation) in `backend/src/models/`
- [X] T010 Configure error handling and global exception handlers in `backend/src/main.py`
- [X] T011 Setup environment configuration management in `backend/src/config.py`
- [X] T012 Implement database session management and async context managers in `backend/src/database.py`
- [X] T013 Initialize MCP SDK and server setup in `backend/src/api/mcp_server.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and manage tasks via MCP tools (Priority: P1) 🎯 MVP

**Goal**: Enable AI agents to interact with task management functionality through MCP-compliant tools to create, read, update, and delete tasks, with all operations respecting user-level data isolation and persisting changes to the database.

**Independent Test**: Can be fully tested by invoking MCP tools to create a task, retrieve it, update its status, and verify all changes are persisted correctly in the database. Authentication context should be verified for each operation.

### Implementation for User Story 1

- [X] T014 [P] [US1] Create User model in `backend/src/models/user.py`
- [X] T015 [P] [US1] Create Task model in `backend/src/models/mcp_task.py`
- [X] T016 [P] [US1] Create MCPToolInvocation model in `backend/src/models/mcp_tool_invocation.py`
- [X] T017 [US1] Implement TaskService in `backend/src/services/mcp_task_service.py`
- [X] T018 [US1] Implement MCPToolService with stateless execution in `backend/src/services/mcp_tool_service.py`
- [X] T019 [US1] Implement create_task MCP tool in `backend/mcp_tools/create_task.py`
- [X] T020 [US1] Implement get_task MCP tool in `backend/mcp_tools/get_task.py`
- [X] T021 [US1] Implement update_task MCP tool in `backend/mcp_tools/update_task.py`
- [X] T022 [US1] Implement delete_task MCP tool in `backend/mcp_tools/delete_task.py`
- [X] T023 [US1] Add database persistence logic for tasks in `backend/src/services/mcp_task_service.py`
- [X] T024 [US1] Add user authentication validation for each MCP tool
- [X] T025 [US1] Add request/response validation models in `backend/src/models/mcp_task.py`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Chain multiple task operations (Priority: P2)

**Goal**: Allow AI agents to sequence multiple MCP tool invocations to perform complex task management workflows while maintaining statelessness and ensuring each tool invocation operates correctly with the authenticated user context.

**Independent Test**: Can be tested by chaining multiple tool invocations in sequence (create, update, complete) and verifying that each step works correctly with proper authentication and data persistence.

### Implementation for User Story 2

- [X] T026 [P] [US2] Add chaining support to MCPToolService in `backend/src/services/mcp_tool_service.py`
- [X] T027 [US2] Update authentication context management across chained invocations in `backend/src/api/deps.py`
- [X] T028 [US2] Implement chained tool execution logic in `backend/src/mcp_server.py`
- [X] T029 [US2] Add validation for chained tool sequence in `backend/src/services/mcp_tool_service.py`
- [X] T030 [US2] Update MCP tool invocation tracking to handle chains in `backend/src/models/mcp_tool_invocation.py`

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Handle tool invocation errors gracefully (Priority: P3)

**Goal**: Ensure that when MCP tools encounter errors during execution (invalid inputs, authentication failures, database issues), the system provides clear error responses that AI agents can interpret and act upon appropriately.

**Independent Test**: Can be tested by simulating various error conditions (malformed inputs, unauthorized access attempts) and verifying that tools return appropriate error messages in a standardized format.

### Implementation for User Story 3

- [X] T031 [P] [US3] Add comprehensive error handling to MCPToolService in `backend/src/services/mcp_tool_service.py`
- [X] T032 [US3] Implement standardized error response format for MCP tools in `backend/src/schemas/error.py`
- [X] T033 [US3] Add input validation for MCP tool parameters in `backend/src/services/mcp_tool_service.py`
- [X] T034 [US3] Add authentication failure handling in `backend/src/api/deps.py`
- [X] T035 [US3] Add database error handling and recovery in `backend/src/services/task_service.py`
- [X] T036 [US3] Update MCP tools to properly surface error details in `backend/mcp_tools/`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T037 [P] Documentation updates in `backend/docs/` and README
- [X] T038 Code cleanup and refactoring across services
- [X] T039 Performance optimization for database queries in `backend/src/services/task_service.py`
- [X] T040 [P] Additional unit tests in `backend/tests/unit/`
- [X] T041 Security hardening (rate limiting, input validation)
- [X] T042 Run quickstart.md validation and update if needed
- [X] T043 Add database migration scripts in `backend/migrations/`
- [X] T044 Set up proper logging configuration in `backend/src/logging_config.py`
- [X] T045 Update MCP server configuration for production in `backend/src/config.py`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Models before services
- Services before endpoints/tools
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all models for User Story 1 together:
Task: "Create User model in backend/src/models/user.py"
Task: "Create Task model in backend/src/models/task.py"
Task: "Create MCPToolInvocation model in backend/src/models/mcp_tool_invocation.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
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
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence