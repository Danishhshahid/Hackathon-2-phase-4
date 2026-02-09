---

description: "Task list for Modern TODO Frontend Application implementation"
---

# Tasks: Modern TODO Frontend Application

**Input**: Design documents from `/specs/3-todo-frontend/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, contracts/api-integration.md, quickstart.md

**Tests**: Tests are NOT included in this implementation (not requested in specification)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Frontend application**: `frontend/` (new Next.js project)
- All paths shown below use this structure

## Phase 1: Setup (Project Initialization)

**Purpose**: Initialize Next.js project with TypeScript and core dependencies

- [x] T001 Create Next.js project with TypeScript and Tailwind CSS (npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir)
- [x] T002 [P] Install core dependencies (npm install @tanstack/react-query framer-motion lucide-react better-auth in frontend/)
- [x] T003 [P] Create environment configuration files (frontend/.env.local and frontend/.env.example with API_URL, BETTER_AUTH_SECRET, JWT_SECRET)
- [x] T004 [P] Configure Tailwind CSS with custom theme in frontend/tailwind.config.ts (colors, animations, keyframes)
- [x] T005 [P] Create directory structure (frontend/app/(auth), frontend/app/(dashboard), frontend/components, frontend/lib, frontend/hooks)
- [x] T006 [P] Update frontend/next.config.js with environment variables and optimization settings
- [x] T007 [P] Create TypeScript configuration in frontend/tsconfig.json with path aliases (@/ for root)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 Create TypeScript types in frontend/lib/api/types.ts (Task, TaskCreate, TaskUpdate, APIError interfaces)
- [x] T009 Create API client with JWT auth in frontend/lib/api/client.ts (fetch wrapper with Authorization header, error handling, 401 redirect)
- [x] T010 Create task API methods in frontend/lib/api/tasks.ts (list, create, update, toggleComplete, delete functions)
- [x] T011 Configure Better Auth in frontend/lib/auth/better-auth.ts (JWT token management, session handling)
- [x] T012 Create auth utilities in frontend/lib/auth/session.ts (getJWTToken, redirectToLogin, signOut functions)
- [x] T013 Create React Query provider in frontend/app/providers.tsx (QueryClientProvider with default options)
- [x] T014 Create utility functions in frontend/lib/utils/cn.ts (classNames utility for Tailwind)
- [x] T015 Create animation variants in frontend/lib/utils/animations.ts (taskVariants, fadeIn, slideIn, exit animations)
- [x] T016 Create reusable Button component in frontend/components/ui/Button.tsx (variants: primary, secondary, danger with Tailwind)
- [x] T017 [P] Create reusable Input component in frontend/components/ui/Input.tsx (text input with label, error state)
- [x] T018 [P] Create reusable Card component in frontend/components/ui/Card.tsx (container with shadow and padding)
- [x] T019 [P] Create LoadingSpinner component in frontend/components/ui/LoadingSpinner.tsx (animated spinner with Framer Motion)
- [x] T020 Create root layout in frontend/app/layout.tsx (HTML structure, global styles, React Query provider, metadata)
- [x] T021 Create global styles in frontend/app/globals.css (Tailwind directives, custom CSS variables, base styles)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - View and Manage Personal Task List (Priority: P1) 🎯 MVP

**Goal**: Enable users to view their task list and mark tasks as complete with animations

**Independent Test**: Log in, view task list, mark tasks complete, verify animations and backend sync

### Implementation for User Story 1

- [x] T022 [P] [US1] Create useTasks hook in frontend/hooks/useTasks.ts (React Query hook for fetching tasks with caching)
- [x] T023 [P] [US1] Create useToggleTask hook in frontend/hooks/useToggleTask.ts (mutation hook with optimistic update for completion toggle)
- [x] T024 [US1] Create TaskItem component in frontend/components/tasks/TaskItem.tsx (display task with title, description, completion checkbox, animations)
- [x] T025 [US1] Add completion animation to TaskItem (Framer Motion scale animation on toggle, checkmark icon from Lucide)
- [x] T026 [US1] Create TaskList component in frontend/components/tasks/TaskList.tsx (map tasks to TaskItem components, handle empty state)
- [x] T027 [US1] Create EmptyState component in frontend/components/tasks/EmptyState.tsx (friendly message with icon when no tasks exist)
- [x] T028 [US1] Create authenticated layout in frontend/app/(dashboard)/layout.tsx (header with user info, logout button, main content area)
- [x] T029 [US1] Create Header component in frontend/components/layout/Header.tsx (app title, user info, logout button with Better Auth)
- [x] T030 [US1] Create main dashboard page in frontend/app/(dashboard)/page.tsx (fetch and display TaskList, loading state, error handling)
- [x] T031 [US1] Add responsive design to TaskList (Tailwind breakpoints for mobile, tablet, desktop layouts)
- [x] T032 [US1] Add loading state to dashboard page (LoadingSpinner while fetching tasks)
- [x] T033 [US1] Add error handling to dashboard page (error message with retry button on API failure)
- [X] T034 [US1] Test task list display with multiple tasks (verify all tasks render correctly)
- [X] T035 [US1] Test completion toggle with animation (verify optimistic update and backend sync)
- [X] T036 [US1] Test empty state display (verify friendly message when no tasks)
- [X] T037 [US1] Test mobile responsiveness (verify layout works on 320px width)

**Checkpoint**: At this point, User Story 1 should be fully functional - users can view and complete tasks

---

## Phase 4: User Story 2 - Create and Edit Tasks (Priority: P2)

**Goal**: Enable users to create new tasks and edit existing ones with optimistic updates

**Independent Test**: Create new tasks, edit existing tasks, verify immediate UI feedback and backend sync

### Implementation for User Story 2

- [x] T038 [P] [US2] Create useCreateTask hook in frontend/hooks/useCreateTask.ts (mutation hook with optimistic update for task creation)
- [x] T039 [P] [US2] Create useUpdateTask hook in frontend/hooks/useUpdateTask.ts (mutation hook with optimistic update for task editing)
- [x] T040 [US2] Create TaskForm component in frontend/components/tasks/TaskForm.tsx (form with title and description inputs, submit button)
- [x] T041 [US2] Add form validation to TaskForm (title required, max lengths, emoji support, error messages)
- [x] T042 [US2] Add loading state to TaskForm (disable inputs and show spinner during submission)
- [x] T043 [US2] Create modal/dialog for TaskForm in frontend/components/ui/Modal.tsx (overlay, close button, Framer Motion animations)
- [x] T044 [US2] Add "Add Task" button to dashboard page (floating action button with plus icon, opens TaskForm modal)
- [x] T045 [US2] Implement create task flow (open modal, fill form, submit, optimistic update, close modal on success)
- [x] T046 [US2] Add edit button to TaskItem component (pencil icon from Lucide, opens TaskForm modal with existing data)
- [x] T047 [US2] Implement edit task flow (open modal with pre-filled data, update, optimistic update, close modal on success)
- [x] T048 [US2] Add slide-in animation to new tasks (Framer Motion slideIn variant when task appears in list)
- [x] T049 [US2] Add error handling to create/edit flows (show error toast, revert optimistic update on failure)
- [x] T050 [US2] Add duplicate prevention to create button (disable button during submission, debounce clicks)
- [X] T051 [US2] Test task creation with optimistic update (verify task appears immediately, syncs with backend)
- [X] T052 [US2] Test task editing with optimistic update (verify changes appear immediately, syncs with backend)
- [X] T053 [US2] Test emoji support in tasks (verify emojis display correctly in title and description)
- [X] T054 [US2] Test error handling (verify error message and rollback on API failure)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - view, complete, create, edit

---

## Phase 5: User Story 3 - Delete Tasks (Priority: P3)

**Goal**: Enable users to delete tasks with confirmation and smooth animations

**Independent Test**: Delete tasks, verify confirmation dialog, animation, and backend sync

### Implementation for User Story 3

- [x] T055 [P] [US3] Create useDeleteTask hook in frontend/hooks/useDeleteTask.ts (mutation hook with optimistic update for task deletion)
- [x] T056 [US3] Create ConfirmDialog component in frontend/components/ui/ConfirmDialog.tsx (modal with title, message, confirm/cancel buttons)
- [x] T057 [US3] Add delete button to TaskItem component (trash icon from Lucide, opens confirmation dialog)
- [x] T058 [US3] Implement delete task flow (open confirmation, confirm, optimistic update with exit animation, remove from list)
- [x] T059 [US3] Add exit animation to deleted tasks (Framer Motion slide-out animation before removal)
- [x] T060 [US3] Add error handling to delete flow (show error toast, revert optimistic update on failure, restore task in list)
- [X] T061 [US3] Test task deletion with confirmation (verify dialog appears, task removed on confirm)
- [X] T062 [US3] Test deletion animation (verify smooth slide-out animation)
- [X] T063 [US3] Test deletion persistence (verify task doesn't reappear after page refresh)
- [X] T064 [US3] Test error handling (verify error message and rollback on API failure)

**Checkpoint**: All user stories should now be independently functional - full CRUD operations with animations

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Authentication, error handling, performance optimization, and final polish

- [X] T065 [P] Create login page in frontend/app/(auth)/login/page.tsx (email/password form, Better Auth integration)
- [X] T066 [P] Create signup page in frontend/app/(auth)/signup/page.tsx (registration form, Better Auth integration)
- [X] T067 [P] Create auth layout in frontend/app/(auth)/layout.tsx (centered form layout, branding)
- [X] T068 Add authentication middleware in frontend/middleware.ts (protect dashboard routes, redirect unauthenticated users)
- [X] T069 Add 401 error handling to API client (detect token expiration, redirect to login, preserve state)
- [X] T070 Create Toast notification component in frontend/components/ui/Toast.tsx (success, error, info messages with auto-dismiss)
- [X] T071 Add toast notifications to all mutations (success messages for create/edit/delete/complete)
- [X] T072 Add scroll position preservation (maintain scroll when tasks update, use React refs)
- [X] T073 Add keyboard shortcuts (Enter to submit forms, Escape to close modals, Space to toggle completion)
- [X] T074 Add accessibility attributes (ARIA labels, roles, keyboard navigation, focus management)
- [X] T075 Optimize bundle size (dynamic imports for heavy components, tree-shake unused icons)
- [X] T076 Add loading skeleton for task list (placeholder cards while fetching, smooth transition to real data)
- [X] T077 Add network status indicator (offline banner, retry button when connection lost)
- [X] T078 Add rate limiting to API calls (debounce rapid requests, prevent spam)
- [X] T079 Add meta tags and SEO in frontend/app/layout.tsx (title, description, Open Graph tags)
- [X] T080 Test authentication flow (login, signup, logout, token refresh)
- [X] T081 Test error scenarios (network failure, 500 errors, validation errors)
- [X] T082 Test performance with 100+ tasks (verify smooth scrolling, no lag)
- [X] T083 Test mobile experience on real device (touch interactions, responsive layout, animations)
- [X] T084 Run Lighthouse audit (performance, accessibility, best practices, SEO scores)
- [X] T085 Final UX polish (spacing, colors, typography, micro-interactions)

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
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Builds on US1 but independently testable

### Within Each User Story

- Hooks before components (T022-T023 before T024-T027 for US1)
- Components before pages (T024-T027 before T030 for US1)
- Core functionality before polish (T038-T047 before T048-T050 for US2)
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T002, T003, T004, T005, T006, T007)
- Reusable UI components marked [P] can run in parallel (T017, T018, T019)
- Hooks marked [P] can run in parallel within each story (T022-T023 for US1, T038-T039 for US2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Polish tasks marked [P] can run in parallel (T065, T066, T067)

---

## Parallel Example: User Story 1

```bash
# Launch all hooks for User Story 1 together:
Task T022: "Create useTasks hook in frontend/hooks/useTasks.ts"
Task T023: "Create useToggleTask hook in frontend/hooks/useToggleTask.ts"

# Then launch component development:
Task T024: "Create TaskItem component in frontend/components/tasks/TaskItem.tsx"
Task T026: "Create TaskList component in frontend/components/tasks/TaskList.tsx"
Task T027: "Create EmptyState component in frontend/components/tasks/EmptyState.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (7 tasks)
2. Complete Phase 2: Foundational (14 tasks)
3. Complete Phase 3: User Story 1 (16 tasks)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

**Total MVP**: 37 tasks
**Delivers**: View task list, mark tasks complete, animations, responsive design

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready (21 tasks)
2. Add User Story 1 → Test independently → Deploy/Demo (MVP! 37 tasks total)
3. Add User Story 2 → Test independently → Deploy/Demo (54 tasks total)
4. Add User Story 3 → Test independently → Deploy/Demo (64 tasks total)
5. Add Polish → Final release (85 tasks total)
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (21 tasks)
2. Once Foundational is done:
   - Developer A: User Story 1 (T022-T037)
   - Developer B: User Story 2 (T038-T054)
   - Developer C: User Story 3 (T055-T064)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Tests are NOT included (not requested in specification)
- Follow interactive-first implementation approach per ADR-003
- Use optimistic updates for all mutations (instant feedback)
- Animations should be subtle and performant (60fps target)
- Mobile-first responsive design (320px minimum width)
- **Authentication**: Better Auth handles JWT token management automatically
- **API Integration**: All requests include JWT token via API client
- **Performance**: React Query handles caching, deduplication, and refetching
