# Data Model: Core Task Management Backend

**Feature**: 1-task-backend
**Date**: 2026-01-16
**Purpose**: Define database schema and entity relationships

## Entity: Task

### Overview

The Task entity represents a single task item owned by a user. It captures the essential information needed for task management: identification, ownership, content, status, and timestamps.

### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, Auto-generated | Unique identifier for the task |
| user_id | String | Not Null, Indexed | Owner identifier (links to user) |
| title | String | Not Null, Length: 1-200 | Task title (required) |
| description | String | Nullable, Length: 0-1000 | Task description (optional) |
| is_completed | Boolean | Not Null, Default: False | Completion status |
| created_at | DateTime | Not Null, Auto-generated | Creation timestamp (UTC) |
| updated_at | DateTime | Not Null, Auto-updated | Last modification timestamp (UTC) |

### Indexes

- **Primary Index**: `id` (UUID, unique)
- **User Index**: `user_id` (for efficient user-scoped queries)
- **Composite Index**: `(user_id, created_at DESC)` (for ordered task lists)

### Validation Rules

**Title**:
- Required (cannot be null or empty)
- Minimum length: 1 character
- Maximum length: 200 characters
- Trimmed of leading/trailing whitespace

**Description**:
- Optional (can be null or empty)
- Maximum length: 1000 characters
- Trimmed of leading/trailing whitespace

**User ID**:
- Required (cannot be null or empty)
- Format: String (alphanumeric, prepared for future UUID format)
- Provided in request (header or query parameter)

**Completion Status**:
- Boolean value (true/false)
- Defaults to false on creation
- Can be toggled via PATCH endpoint

### State Transitions

```
[New Task]
    ↓
[Created] (is_completed = false)
    ↓
    ├─→ [Completed] (is_completed = true)
    │       ↓
    │   [Incomplete] (is_completed = false)
    │       ↓
    └───────┘
    ↓
[Deleted] (permanently removed)
```

**Valid Transitions**:
- Created → Completed (mark as done)
- Completed → Incomplete (reopen task)
- Any state → Deleted (permanent removal)

**Invalid Transitions**:
- None (all transitions are valid)

### Relationships

**Current Phase**:
- No relationships (single entity)
- user_id is a string field (not a foreign key)

**Future Phases** (authentication integration):
- Task belongs to User (many-to-one)
- Foreign key: `user_id` references `users.id`
- Cascade delete: When user deleted, all tasks deleted

### SQLModel Definition

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

class Task(SQLModel, table=True):
    """Task entity for task management system."""

    __tablename__ = "tasks"

    # Primary key
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Ownership
    user_id: str = Field(index=True, nullable=False)

    # Content
    title: str = Field(min_length=1, max_length=200, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)

    # Status
    is_completed: bool = Field(default=False, nullable=False)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "user_123",
                "title": "Complete project documentation",
                "description": "Write comprehensive docs for the API",
                "is_completed": False,
                "created_at": "2026-01-16T10:30:00Z",
                "updated_at": "2026-01-16T10:30:00Z"
            }
        }
```

### Request/Response Models

**TaskCreate** (POST /tasks):
```python
class TaskCreate(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
```

**TaskUpdate** (PUT /tasks/{id}):
```python
class TaskUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
```

**TaskResponse** (all read operations):
```python
class TaskResponse(SQLModel):
    id: UUID
    user_id: str
    title: str
    description: Optional[str]
    is_completed: bool
    created_at: datetime
    updated_at: datetime
```

### Database Migration

**Initial Schema Creation**:
```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_created ON tasks(user_id, created_at DESC);
```

**Automatic Timestamp Update**:
```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_tasks_updated_at
    BEFORE UPDATE ON tasks
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

### Query Patterns

**List user's tasks** (ordered by newest first):
```python
tasks = await session.exec(
    select(Task)
    .where(Task.user_id == user_id)
    .order_by(Task.created_at.desc())
)
```

**Get specific task** (with ownership check):
```python
task = await session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == user_id)
)
```

**Update task** (with ownership check):
```python
task = await session.get(Task, task_id)
if task and task.user_id == user_id:
    task.title = new_title
    task.updated_at = datetime.utcnow()
    await session.commit()
```

**Delete task** (with ownership check):
```python
task = await session.exec(
    select(Task)
    .where(Task.id == task_id, Task.user_id == user_id)
)
if task:
    await session.delete(task)
    await session.commit()
```

### Performance Considerations

**Indexes**:
- Primary key index on `id` (automatic)
- Index on `user_id` for user-scoped queries
- Composite index on `(user_id, created_at DESC)` for ordered lists

**Query Optimization**:
- All queries filter by user_id (uses index)
- No N+1 queries (single query per operation)
- Limit result sets (pagination in future phases)

**Connection Pooling**:
- Async sessions prevent blocking
- Pool size: 10 connections
- Max overflow: 20 connections
- Connection recycling: 1 hour

### Data Integrity

**Constraints**:
- NOT NULL on required fields (id, user_id, title, is_completed, timestamps)
- Length constraints on text fields (title: 200, description: 1000)
- Default values (is_completed: false, timestamps: now)

**Validation**:
- Pydantic validation in SQLModel (automatic)
- Application-level validation in request models
- Database-level constraints (NOT NULL, length)

### Security Considerations

**User Isolation**:
- All queries filter by user_id
- No cross-user data access possible
- Ownership checked before updates/deletes

**Input Sanitization**:
- Pydantic validation prevents injection
- SQLModel parameterized queries (no SQL injection)
- Length limits prevent DoS via large payloads

**Future Authentication**:
- user_id currently a string (flexible)
- Ready for foreign key when User table added
- Prepared for JWT-based user identification
