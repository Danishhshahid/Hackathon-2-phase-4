# API Integration Contracts

**Feature**: 3-todo-frontend
**Date**: 2026-01-16
**Purpose**: Document backend API integration patterns and contracts

## Backend API Endpoints

**Base URL**: `http://localhost:8000` (configurable via `NEXT_PUBLIC_API_URL`)

### Authentication

**All requests require JWT authentication**:
```
Authorization: Bearer <jwt_token>
```

**Token Management**:
- Tokens issued by Better Auth on frontend
- Token automatically refreshed before expiration
- 401 responses trigger redirect to login

---

## Task Endpoints

### GET /tasks - List All Tasks

**Purpose**: Retrieve all tasks for the authenticated user

**Request**:
```http
GET /tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response** (200 OK):
```json
[
  {
    "id": "3554a584-dd42-48d8-bbe5-0ab357c2435c",
    "user_id": "test_user_123",
    "title": "Complete project documentation",
    "description": "Write comprehensive docs for the API",
    "is_completed": false,
    "created_at": "2026-01-16T10:38:27.738312",
    "updated_at": "2026-01-16T10:38:27.738315"
  }
]
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `500 Internal Server Error`: Backend error

**Frontend Implementation**:
```typescript
// lib/api/tasks.ts
export async function listTasks(): Promise<Task[]> {
  const token = await getJWTToken();

  const response = await fetch(`${API_URL}/tasks`, {
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  if (response.status === 401) {
    redirectToLogin();
  }

  if (!response.ok) {
    throw new Error('Failed to fetch tasks');
  }

  return response.json();
}
```

---

### POST /tasks - Create Task

**Purpose**: Create a new task for the authenticated user

**Request**:
```http
POST /tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "title": "New task title",
  "description": "Optional task description"
}
```

**Response** (201 Created):
```json
{
  "id": "634ed2d5-0423-4342-8d19-1199c7c92b18",
  "user_id": "test_user_123",
  "title": "New task title",
  "description": "Optional task description",
  "is_completed": false,
  "created_at": "2026-01-16T10:45:00.123456",
  "updated_at": "2026-01-16T10:45:00.123456"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid request body (missing title, title too long)
- `401 Unauthorized`: Missing or invalid JWT token
- `500 Internal Server Error`: Backend error

**Frontend Implementation with Optimistic Update**:
```typescript
// hooks/useTasks.ts
export function useCreateTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: TaskCreate) => {
      const token = await getJWTToken();

      const response = await fetch(`${API_URL}/tasks`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) throw new Error('Failed to create task');
      return response.json();
    },
    onMutate: async (newTask) => {
      await queryClient.cancelQueries({ queryKey: ['tasks'] });
      const previousTasks = queryClient.getQueryData(['tasks']);

      queryClient.setQueryData(['tasks'], (old: Task[]) => [
        ...old,
        { ...newTask, id: 'temp-id', created_at: new Date().toISOString() },
      ]);

      return { previousTasks };
    },
    onError: (err, newTask, context) => {
      queryClient.setQueryData(['tasks'], context?.previousTasks);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });
}
```

---

### GET /tasks/{task_id} - Get Single Task

**Purpose**: Retrieve a specific task by ID

**Request**:
```http
GET /tasks/3554a584-dd42-48d8-bbe5-0ab357c2435c HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response** (200 OK):
```json
{
  "id": "3554a584-dd42-48d8-bbe5-0ab357c2435c",
  "user_id": "test_user_123",
  "title": "Complete project documentation",
  "description": "Write comprehensive docs for the API",
  "is_completed": false,
  "created_at": "2026-01-16T10:38:27.738312",
  "updated_at": "2026-01-16T10:38:27.738315"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task does not exist
- `500 Internal Server Error`: Backend error

---

### PUT /tasks/{task_id} - Update Task

**Purpose**: Update task title and/or description

**Request**:
```http
PUT /tasks/3554a584-dd42-48d8-bbe5-0ab357c2435c HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "title": "Updated task title",
  "description": "Updated description"
}
```

**Response** (200 OK):
```json
{
  "id": "3554a584-dd42-48d8-bbe5-0ab357c2435c",
  "user_id": "test_user_123",
  "title": "Updated task title",
  "description": "Updated description",
  "is_completed": false,
  "created_at": "2026-01-16T10:38:27.738312",
  "updated_at": "2026-01-16T10:50:00.123456"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid request body
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task does not exist
- `500 Internal Server Error`: Backend error

**Frontend Implementation with Optimistic Update**:
```typescript
export function useUpdateTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ id, data }: { id: string; data: TaskUpdate }) => {
      const token = await getJWTToken();

      const response = await fetch(`${API_URL}/tasks/${id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) throw new Error('Failed to update task');
      return response.json();
    },
    onMutate: async ({ id, data }) => {
      await queryClient.cancelQueries({ queryKey: ['tasks'] });
      const previousTasks = queryClient.getQueryData(['tasks']);

      queryClient.setQueryData(['tasks'], (old: Task[]) =>
        old.map(task => task.id === id ? { ...task, ...data } : task)
      );

      return { previousTasks };
    },
    onError: (err, variables, context) => {
      queryClient.setQueryData(['tasks'], context?.previousTasks);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });
}
```

---

### PATCH /tasks/{task_id}/complete - Toggle Completion

**Purpose**: Toggle task completion status

**Request**:
```http
PATCH /tasks/3554a584-dd42-48d8-bbe5-0ab357c2435c/complete HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response** (200 OK):
```json
{
  "id": "3554a584-dd42-48d8-bbe5-0ab357c2435c",
  "user_id": "test_user_123",
  "title": "Complete project documentation",
  "description": "Write comprehensive docs for the API",
  "is_completed": true,
  "created_at": "2026-01-16T10:38:27.738312",
  "updated_at": "2026-01-16T10:55:00.123456"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task does not exist
- `500 Internal Server Error`: Backend error

**Frontend Implementation with Animation**:
```typescript
export function useToggleTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (id: string) => {
      const token = await getJWTToken();

      const response = await fetch(`${API_URL}/tasks/${id}/complete`, {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (!response.ok) throw new Error('Failed to toggle task');
      return response.json();
    },
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: ['tasks'] });
      const previousTasks = queryClient.getQueryData(['tasks']);

      queryClient.setQueryData(['tasks'], (old: Task[]) =>
        old.map(task =>
          task.id === id
            ? { ...task, is_completed: !task.is_completed }
            : task
        )
      );

      return { previousTasks };
    },
    onError: (err, id, context) => {
      queryClient.setQueryData(['tasks'], context?.previousTasks);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });
}
```

---

### DELETE /tasks/{task_id} - Delete Task

**Purpose**: Permanently delete a task

**Request**:
```http
DELETE /tasks/3554a584-dd42-48d8-bbe5-0ab357c2435c HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response** (200 OK):
```json
{
  "message": "Task deleted successfully"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task does not exist
- `500 Internal Server Error`: Backend error

**Frontend Implementation with Animation**:
```typescript
export function useDeleteTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (id: string) => {
      const token = await getJWTToken();

      const response = await fetch(`${API_URL}/tasks/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (!response.ok) throw new Error('Failed to delete task');
      return response.json();
    },
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: ['tasks'] });
      const previousTasks = queryClient.getQueryData(['tasks']);

      queryClient.setQueryData(['tasks'], (old: Task[]) =>
        old.filter(task => task.id !== id)
      );

      return { previousTasks };
    },
    onError: (err, id, context) => {
      queryClient.setQueryData(['tasks'], context?.previousTasks);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });
}
```

---

## TypeScript Types

```typescript
// lib/api/types.ts

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  is_completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface TaskCreate {
  title: string;
  description?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
}

export interface APIError {
  detail: string;
}
```

---

## Error Handling Strategy

### Network Errors

```typescript
try {
  const tasks = await listTasks();
} catch (error) {
  if (error instanceof TypeError && error.message.includes('fetch')) {
    // Network error - backend unreachable
    showErrorToast('Unable to connect to server. Please check your connection.');
  } else {
    // Other error
    showErrorToast('An unexpected error occurred. Please try again.');
  }
}
```

### Authentication Errors (401)

```typescript
if (response.status === 401) {
  // Token expired or invalid
  await signOut(); // Clear Better Auth session
  router.push('/login'); // Redirect to login
}
```

### Authorization Errors (403)

```typescript
if (response.status === 403) {
  // User trying to access another user's task
  showErrorToast('You do not have permission to access this task.');
}
```

### Validation Errors (400)

```typescript
if (response.status === 400) {
  const error = await response.json();
  showErrorToast(error.detail || 'Invalid request. Please check your input.');
}
```

---

## Testing Integration

### Manual Testing with cURL

```bash
# Get JWT token from Better Auth
TOKEN="your-jwt-token-here"

# List tasks
curl -X GET "http://localhost:8000/tasks" \
  -H "Authorization: Bearer $TOKEN"

# Create task
curl -X POST "http://localhost:8000/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Task","description":"Testing API"}'

# Update task
curl -X PUT "http://localhost:8000/tasks/TASK_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Updated Title"}'

# Toggle completion
curl -X PATCH "http://localhost:8000/tasks/TASK_ID/complete" \
  -H "Authorization: Bearer $TOKEN"

# Delete task
curl -X DELETE "http://localhost:8000/tasks/TASK_ID" \
  -H "Authorization: Bearer $TOKEN"
```

### E2E Testing with Playwright

```typescript
// tests/e2e/tasks.spec.ts
import { test, expect } from '@playwright/test';

test('create and complete task', async ({ page }) => {
  // Login
  await page.goto('/login');
  await page.fill('[name="email"]', 'test@example.com');
  await page.fill('[name="password"]', 'password123');
  await page.click('button[type="submit"]');

  // Wait for dashboard
  await page.waitForURL('/');

  // Create task
  await page.click('button:has-text("Add Task")');
  await page.fill('[name="title"]', 'Test Task');
  await page.fill('[name="description"]', 'Test Description');
  await page.click('button:has-text("Create")');

  // Verify task appears
  await expect(page.locator('text=Test Task')).toBeVisible();

  // Complete task
  await page.click('[aria-label="Complete task"]');

  // Verify completion animation and state
  await expect(page.locator('[data-completed="true"]')).toBeVisible();
});
```

---

## Performance Considerations

### Request Deduplication

React Query automatically deduplicates identical requests:
```typescript
// Multiple components calling useTasks() will only trigger one API request
const { data: tasks } = useQuery({
  queryKey: ['tasks'],
  queryFn: listTasks,
  staleTime: 5000, // Consider data fresh for 5 seconds
});
```

### Caching Strategy

```typescript
// Configure React Query cache
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5000, // 5 seconds
      cacheTime: 300000, // 5 minutes
      refetchOnWindowFocus: true,
      retry: 1,
    },
  },
});
```

### Optimistic Updates

All mutations use optimistic updates for instant feedback:
1. Update UI immediately
2. Send API request
3. On success: Refetch to sync
4. On error: Rollback to previous state

---

## Security Checklist

- [x] JWT token attached to all requests
- [x] Token stored securely (Better Auth handles this)
- [x] 401 errors trigger logout and redirect
- [x] No sensitive data in localStorage
- [x] HTTPS in production
- [x] CORS configured on backend
- [x] Input validation on frontend and backend
- [x] XSS protection (React escapes by default)
