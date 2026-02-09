# Quickstart Guide: Core Task Management Backend

**Feature**: 1-task-backend
**Date**: 2026-01-16
**Purpose**: Step-by-step guide to set up and run the backend locally

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git
- Neon PostgreSQL account (free tier available at neon.tech)
- Code editor (VS Code, PyCharm, etc.)

## Setup Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
git checkout 1-task-backend
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Required packages** (requirements.txt):
```
fastapi==0.104.1
sqlmodel==0.0.14
uvicorn[standard]==0.24.0
asyncpg==0.29.0
pydantic==2.5.0
python-dotenv==1.0.0
```

**Development dependencies** (requirements-dev.txt):
```
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
```

### 4. Set Up Neon PostgreSQL Database

1. Go to [neon.tech](https://neon.tech) and create a free account
2. Create a new project (e.g., "task-management-backend")
3. Copy the connection string from the dashboard
4. The connection string format:
   ```
   postgresql://user:password@host/database?sslmode=require
   ```

### 5. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# Copy example file
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Database
DATABASE_URL=postgresql://user:password@host/database?sslmode=require

# Environment
ENVIRONMENT=development

# Logging
LOG_LEVEL=info

# CORS (optional - for frontend integration)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Connection Pool (optional - defaults shown)
MAX_CONNECTIONS=10
```

### 6. Initialize Database Schema

Run the database migration to create the tasks table:

```bash
# From backend/ directory
python -m src.database init
```

Or manually execute the SQL from `data-model.md`:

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

-- Trigger for automatic updated_at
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

### 7. Run the Backend Server

```bash
# From backend/ directory
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at `http://localhost:8000`

### 8. Verify Installation

Open your browser and navigate to:

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **Health Check**: http://localhost:8000/health (if implemented)

## Testing the API

### Using Swagger UI (Recommended for Development)

1. Go to http://localhost:8000/docs
2. Click on any endpoint to expand it
3. Click "Try it out"
4. Fill in the parameters (use `user_123` as user_id for testing)
5. Click "Execute"
6. View the response

### Using cURL

**Create a task**:
```bash
curl -X POST "http://localhost:8000/tasks?user_id=user_123" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive docs for the API"
  }'
```

**List all tasks**:
```bash
curl -X GET "http://localhost:8000/tasks?user_id=user_123"
```

**Get specific task**:
```bash
curl -X GET "http://localhost:8000/tasks/{task_id}?user_id=user_123"
```

**Update a task**:
```bash
curl -X PUT "http://localhost:8000/tasks/{task_id}?user_id=user_123" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated title",
    "description": "Updated description"
  }'
```

**Toggle completion**:
```bash
curl -X PATCH "http://localhost:8000/tasks/{task_id}/complete?user_id=user_123"
```

**Delete a task**:
```bash
curl -X DELETE "http://localhost:8000/tasks/{task_id}?user_id=user_123"
```

### Using Python (httpx)

```python
import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Create task
        response = await client.post(
            "/tasks",
            params={"user_id": "user_123"},
            json={
                "title": "Test task",
                "description": "Testing the API"
            }
        )
        print(f"Created: {response.json()}")

        # List tasks
        response = await client.get("/tasks", params={"user_id": "user_123"})
        print(f"Tasks: {response.json()}")

asyncio.run(test_api())
```

## Running Tests

### Unit Tests

```bash
# From backend/ directory
pytest tests/test_task_service.py -v
```

### Integration Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### Test Database Setup

For integration tests, use a separate Neon branch:

1. Create a new branch in Neon dashboard (e.g., "test")
2. Copy the test branch connection string
3. Set `TEST_DATABASE_URL` in `.env`:
   ```env
   TEST_DATABASE_URL=postgresql://user:password@host/database?sslmode=require
   ```

## Project Structure

```
backend/
├── src/
│   ├── models/
│   │   └── task.py          # Task SQLModel definition
│   ├── routes/
│   │   └── tasks.py         # Task API endpoints
│   ├── services/
│   │   └── task_service.py  # Task business logic
│   ├── database.py          # Database connection
│   ├── config.py            # Configuration
│   └── main.py              # FastAPI app
├── tests/
│   ├── test_task_routes.py  # API tests
│   └── test_task_service.py # Service tests
├── requirements.txt         # Dependencies
├── requirements-dev.txt     # Dev dependencies
├── .env.example             # Environment template
└── README.md                # Documentation
```

## Common Issues and Solutions

### Issue: Database connection fails

**Solution**:
- Verify DATABASE_URL is correct
- Check Neon project is active (not suspended)
- Ensure SSL mode is included: `?sslmode=require`
- Check firewall/network settings

### Issue: Import errors

**Solution**:
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.11+)

### Issue: Port 8000 already in use

**Solution**:
- Use a different port: `uvicorn src.main:app --port 8001`
- Or kill the process using port 8000

### Issue: CORS errors when calling from frontend

**Solution**:
- Add frontend origin to CORS_ORIGINS in `.env`
- Restart the server after changing `.env`

## Development Workflow

1. **Make changes** to code in `src/`
2. **Server auto-reloads** (if using `--reload` flag)
3. **Test changes** via Swagger UI or cURL
4. **Run tests** to verify correctness
5. **Commit changes** with descriptive message

## Next Steps

After completing setup:

1. Review the API documentation at `/docs`
2. Test all endpoints with different user_ids to verify isolation
3. Run the test suite to ensure everything works
4. Integrate with frontend (if applicable)
5. Review `data-model.md` for database schema details
6. Review `contracts/openapi.yaml` for complete API specification

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com
- **Neon Documentation**: https://neon.tech/docs
- **Pydantic Documentation**: https://docs.pydantic.dev

## Support

For issues or questions:
- Check the API documentation at `/docs`
- Review error messages in server logs
- Consult `research.md` for technology decisions
- Refer to `data-model.md` for database schema
