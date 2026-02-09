# Implementation Plan: Modern TODO Frontend Application

**Branch**: `3-todo-frontend` | **Date**: 2026-01-16 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/3-todo-frontend/spec.md`

## Summary

Build a modern, interactive TODO application using Next.js App Router with Better Auth for authentication. The frontend consumes the FastAPI backend's REST API, implementing optimistic UI updates, smooth animations, and responsive design. Following ADR-003's interaction-first approach, UI states, animations, and visual feedback are designed alongside functionality to create a polished, engaging user experience.

## Technical Context

**Language/Version**: TypeScript 5.3+, Node.js 20+
**Primary Dependencies**: Next.js 14+ (App Router), React 18+, Better Auth 1.0+, Tailwind CSS 3.4+, Framer Motion 11+ (animations)
**Storage**: No local storage (backend-driven state)
**Testing**: Vitest 1.0+ (unit tests), Playwright 1.40+ (E2E tests)
**Target Platform**: Modern browsers (Chrome, Firefox, Safari, Edge), mobile responsive
**Project Type**: Frontend web application (Next.js)
**Performance Goals**: <2s initial load, <1s task operations, <500ms animations, 60fps interactions
**Constraints**: REST API only, JWT authentication, optimistic updates, mobile-first responsive design
**Scale/Scope**: Single-user TODO app, 100+ tasks supported, real-time UI feedback
**Authentication**: Better Auth with JWT tokens, automatic token refresh, secure session management

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Correctness of API Behavior and Data Persistence
- ✅ API integration behavior explicitly defined (REST endpoints, JWT auth, error handling)
- ✅ Optimistic updates with backend sync ensure data consistency
- ✅ Error states clearly specified (network failures, auth errors, validation errors)

### Principle II: Clear, Predictable RESTful Design
- ✅ Standard REST API consumption (GET, POST, PUT, DELETE)
- ✅ JWT Bearer token authentication on all requests
- ✅ HTTP status code handling (200, 201, 401, 403, 404, 500)

### Principle III: Strong Data Ownership Guarantees
- ✅ User identity from JWT token ensures data isolation
- ✅ All API requests scoped to authenticated user
- ✅ No cross-user data access possible (enforced by backend)

### Principle IV: Maintainable and Modular Backend Architecture
- ✅ Clear separation: components, API client, auth utilities, UI state management
- ✅ Reusable components (TaskList, TaskItem, TaskForm)
- ✅ Single responsibility: each component handles one concern

### Principle V: Performance Suitable for Serverless Databases
- ✅ Optimistic updates reduce perceived latency
- ✅ Efficient API calls (no N+1 queries from frontend)
- ✅ Minimal re-renders with React optimization

### Principle VI: Strong Identity Verification and API Security
- ✅ JWT token attached to every API request
- ✅ Better Auth manages token lifecycle and refresh
- ✅ Authentication errors handled gracefully (redirect to login)
- ✅ No sensitive data stored in client-side storage

**Status**: ✅ All constitutional requirements satisfied (frontend integration with secure backend)

## Project Structure

### Documentation (this feature)

```text
specs/3-todo-frontend/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 output (technology decisions)
├── quickstart.md        # Phase 1 output (development setup guide)
├── adr/
│   └── 003-interactive-first.md  # Architecture decision record
└── contracts/
    └── api-integration.md  # Backend API integration patterns
```

### Source Code (new frontend application)

```text
frontend/
├── app/
│   ├── (auth)/
│   │   ├── login/
│   │   │   └── page.tsx         # Login page
│   │   └── signup/
│   │       └── page.tsx         # Signup page
│   ├── (dashboard)/
│   │   ├── layout.tsx           # Authenticated layout
│   │   └── page.tsx             # Main TODO list page
│   ├── layout.tsx               # Root layout
│   └── globals.css              # Global styles
├── components/
│   ├── ui/
│   │   ├── Button.tsx           # Reusable button component
│   │   ├── Input.tsx            # Reusable input component
│   │   ├── Card.tsx             # Reusable card component
│   │   └── LoadingSpinner.tsx  # Loading indicator
│   ├── tasks/
│   │   ├── TaskList.tsx         # Task list container
│   │   ├── TaskItem.tsx         # Individual task component
│   │   ├── TaskForm.tsx         # Create/edit task form
│   │   └── EmptyState.tsx      # Empty task list state
│   └── layout/
│       ├── Header.tsx           # App header with user info
│       └── Footer.tsx           # App footer
├── lib/
│   ├── api/
│   │   ├── client.ts            # API client with JWT auth
│   │   ├── tasks.ts             # Task API methods
│   │   └── types.ts             # API type definitions
│   ├── auth/
│   │   ├── better-auth.ts       # Better Auth configuration
│   │   └── session.ts           # Session utilities
│   └── utils/
│       ├── cn.ts                # Class name utility
│       └── animations.ts        # Animation variants
├── hooks/
│   ├── useTasks.ts              # Task data fetching hook
│   ├── useOptimistic.ts         # Optimistic update hook
│   └── useAuth.ts               # Authentication hook
├── public/
│   └── icons/                   # Static icons and images
├── .env.local                   # Environment variables
├── .env.example                 # Environment template
├── next.config.js               # Next.js configuration
├── tailwind.config.ts           # Tailwind CSS configuration
├── tsconfig.json                # TypeScript configuration
└── package.json                 # Dependencies
```

**Structure Decision**: Next.js App Router structure with route groups for authentication and dashboard. Components organized by feature (tasks, layout, ui). API client centralized in lib/ for reusability. Hooks provide data fetching and state management logic.

## Complexity Tracking

No constitutional violations requiring justification.

**Justification for Framer Motion**: Per ADR-003, interaction-first approach requires smooth animations. Framer Motion chosen for declarative animation API, performance optimization, and gesture support. Complexity justified by enhanced user experience and reduced animation code.

## Phase 0: Research & Decisions

### Research Topics

1. **Next.js App Router Best Practices**
   - Server vs client components
   - Data fetching patterns
   - Route organization
   - Metadata and SEO

2. **Better Auth Integration**
   - JWT token management
   - Session handling
   - Token refresh strategy
   - Protected routes

3. **Optimistic UI Updates**
   - React state management
   - Rollback strategies
   - Error handling
   - Race condition prevention

4. **Animation Libraries**
   - Framer Motion vs CSS animations
   - Performance considerations
   - Gesture support
   - Animation variants

5. **Mobile Responsiveness**
   - Tailwind breakpoints
   - Touch interactions
   - Mobile-first design
   - Performance on mobile devices

### Decisions Made

**Decision 1: Framer Motion for Animations**
- **Rationale**: Declarative API, excellent performance, gesture support, spring physics. Aligns with ADR-003's interaction-first approach.
- **Alternatives**: CSS animations (less flexible), React Spring (more complex API)

**Decision 2: React Query for Data Fetching**
- **Rationale**: Built-in caching, automatic refetching, optimistic updates, error handling. Simplifies API integration.
- **Alternatives**: SWR (similar but less features), manual fetch (more boilerplate)

**Decision 3: Tailwind CSS for Styling**
- **Rationale**: Utility-first, responsive design, consistent design system, excellent DX. Fast iteration for hackathon.
- **Alternatives**: CSS Modules (more verbose), Styled Components (runtime overhead)

**Decision 4: Lucide Icons**
- **Rationale**: Lightweight, tree-shakeable, consistent design, React components. Perfect for modern UI.
- **Alternatives**: Heroicons (similar), Font Awesome (heavier), custom SVGs (more work)

**Decision 5: Server Components for Layout**
- **Rationale**: Better performance, reduced JavaScript bundle, SEO benefits. Client components only where interactivity needed.
- **Alternatives**: All client components (larger bundle), hybrid approach (chosen)

## Phase 1: Design & Contracts

### Component Architecture

**Task List Flow**:
```
1. User loads dashboard
   ↓
2. Server Component renders layout
   ↓
3. Client Component fetches tasks (React Query)
   ↓
4. Tasks displayed with animations
   ↓
5. User interacts (create, edit, delete, complete)
   ↓
6. Optimistic update (immediate UI feedback)
   ↓
7. API request with JWT token
   ↓
8. Backend response syncs state
   ↓
9. Animation confirms action
```

**Error Paths**:
- Network failure → Show error toast, revert optimistic update
- Auth error (401) → Redirect to login, preserve state
- Validation error (400) → Show inline error, revert update
- Server error (500) → Show error message, allow retry

### API Integration Patterns

**API Client (lib/api/client.ts)**:
```typescript
// Centralized API client with JWT auth
export const apiClient = {
  baseURL: process.env.NEXT_PUBLIC_API_URL,

  async request(endpoint, options) {
    const token = await getJWTToken(); // From Better Auth

    const response = await fetch(`${baseURL}${endpoint}`, {
      ...options,
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    if (response.status === 401) {
      // Token expired, redirect to login
      redirectToLogin();
    }

    if (!response.ok) {
      throw new APIError(response);
    }

    return response.json();
  },
};
```

**Task API Methods (lib/api/tasks.ts)**:
```typescript
export const taskAPI = {
  // GET /tasks - List all tasks
  async list() {
    return apiClient.request('/tasks', { method: 'GET' });
  },

  // POST /tasks - Create task
  async create(data: TaskCreate) {
    return apiClient.request('/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  // PUT /tasks/{id} - Update task
  async update(id: string, data: TaskUpdate) {
    return apiClient.request(`/tasks/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  // PATCH /tasks/{id}/complete - Toggle completion
  async toggleComplete(id: string) {
    return apiClient.request(`/tasks/${id}/complete`, {
      method: 'PATCH',
    });
  },

  // DELETE /tasks/{id} - Delete task
  async delete(id: string) {
    return apiClient.request(`/tasks/${id}`, {
      method: 'DELETE',
    });
  },
};
```

### Optimistic Update Pattern

**useTasks Hook**:
```typescript
export function useTasks() {
  const queryClient = useQueryClient();

  // Fetch tasks
  const { data: tasks, isLoading } = useQuery({
    queryKey: ['tasks'],
    queryFn: taskAPI.list,
  });

  // Create task with optimistic update
  const createMutation = useMutation({
    mutationFn: taskAPI.create,
    onMutate: async (newTask) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ['tasks'] });

      // Snapshot previous value
      const previousTasks = queryClient.getQueryData(['tasks']);

      // Optimistically update
      queryClient.setQueryData(['tasks'], (old) => [
        ...old,
        { ...newTask, id: 'temp-id', created_at: new Date() },
      ]);

      return { previousTasks };
    },
    onError: (err, newTask, context) => {
      // Rollback on error
      queryClient.setQueryData(['tasks'], context.previousTasks);
    },
    onSettled: () => {
      // Refetch to sync with backend
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });

  return { tasks, isLoading, createTask: createMutation.mutate };
}
```

### Animation Variants

**Task Item Animations**:
```typescript
export const taskVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, x: -100 },

  complete: {
    scale: [1, 1.05, 1],
    transition: { duration: 0.3 },
  },

  delete: {
    opacity: 0,
    x: 100,
    transition: { duration: 0.2 },
  },
};
```

### Responsive Design Strategy

**Tailwind Breakpoints**:
- Mobile: 320px - 640px (sm)
- Tablet: 640px - 1024px (md)
- Desktop: 1024px+ (lg)

**Mobile-First Approach**:
- Base styles for mobile
- Progressive enhancement for larger screens
- Touch-friendly targets (min 44x44px)
- Simplified layouts on small screens

## Dependencies & Prerequisites

**Prerequisites**:
- Existing FastAPI backend (from 1-task-backend feature)
- JWT authentication backend (from 2-jwt-auth feature)
- Node.js 20+ installed
- npm or pnpm package manager

**Dependencies**:
- Next.js 14+ (App Router)
- React 18+
- Better Auth 1.0+
- React Query 5+
- Framer Motion 11+
- Tailwind CSS 3.4+
- Lucide Icons
- TypeScript 5.3+

**Integration Points**:
- Backend API at `http://localhost:8000` (configurable)
- JWT token from Better Auth
- Task endpoints: GET, POST, PUT, PATCH, DELETE

## Risks & Mitigation

**Risk 1: Token Expiration During Use**
- **Impact**: User loses session mid-task
- **Mitigation**: Better Auth automatic token refresh, graceful error handling, preserve unsaved changes
- **Detection**: Monitor 401 errors, test token expiration scenarios

**Risk 2: Optimistic Update Race Conditions**
- **Impact**: UI state out of sync with backend
- **Mitigation**: React Query handles race conditions, cancel in-flight requests, refetch on settle
- **Detection**: Test rapid successive operations, monitor state consistency

**Risk 3: Animation Performance on Mobile**
- **Impact**: Janky animations, poor UX
- **Mitigation**: Use GPU-accelerated properties (transform, opacity), test on real devices, reduce motion for accessibility
- **Detection**: Monitor frame rates, test on low-end devices

**Risk 4: Network Failures**
- **Impact**: Operations fail, user frustrated
- **Mitigation**: Clear error messages, retry mechanisms, offline detection, preserve user input
- **Detection**: Test with network throttling, simulate failures

## Next Steps

1. **Phase 0 Complete**: Research documented in research.md
2. **Phase 1 Complete**: Design documented in this plan
3. **Phase 2**: Generate tasks.md with implementation tasks
4. **Phase 3**: Implement frontend application
5. **Phase 4**: Test and validate UX
6. **Phase 5**: Deploy and integrate with backend
