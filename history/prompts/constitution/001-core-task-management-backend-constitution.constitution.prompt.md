---
id: 001
title: Core Task Management Backend Constitution
stage: constitution
date: 2026-01-16
surface: agent
model: claude-haiku-4-5-20251001
feature: none
branch: master
user: Danish Shahid Abbasi
command: /sp.constitution
labels: ["constitution", "backend", "fastapi", "principles", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

```text
/sp.constitution

Project: Core Task Management Backend (FastAPI + Neon PostgreSQL)

Core principles:
- Correctness of API behavior and data persistence
- Clear, predictable RESTful design
- Strong data ownership guarantees
- Maintainable and modular backend architecture
- Performance-suitable for serverless databases

Key standards:
- All API behavior must match the defined endpoint contracts
- All database access must use SQLModel ORM
- Every task must be linked to a user identifier
- Task queries must be scoped by user ownership
- HTTP status codes must accurately reflect outcomes
- Input and output data must be fully validated
- No hardcoded configuration or secrets

Constraints:
- Backend framework: FastAPI (Python)
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- API format: JSON over REST
- Authentication is not enforced in this spec
- Backend must be stateless and async-compatible

Success criteria:
- All task CRUD endpoints function correctly
- Tasks are isolated per user at query level
- No cross-user data access is possible
- API passes functional and edge-case testing
- Codebase adheres fully to this specification
```

## Response snapshot

Created the Core Task Management Backend Constitution v1.0.0 with 5 core principles:

1. **Correctness of API Behavior and Data Persistence** - All endpoints must behave exactly as specified
2. **Clear, Predictable RESTful Design** - Strict REST conventions for all APIs
3. **Strong Data Ownership Guarantees** - Query-level user data isolation enforced
4. **Maintainable and Modular Backend Architecture** - Clear separation of models, services, and API layers
5. **Performance Suitable for Serverless Databases** - Optimized for Neon Serverless PostgreSQL characteristics

Added sections for Technical Constraints (FastAPI, SQLModel, Neon PostgreSQL stack) and Development Standards (7 mandatory standards including contract compliance, ORM usage, validation, and configuration management).

Established Governance section with amendment process, compliance review requirements, and complexity justification rules.

Reviewed and validated consistency with existing templates (plan-template.md, spec-template.md, tasks-template.md).

## Outcome

- ✅ Impact: Initial constitution established for backend project governance
- 🧪 Tests: No tests (documentation artifact)
- 📁 Files: Created/updated .specify/memory/constitution.md
- 🔁 Next prompts: /sp.specify to create feature specifications, /sp.plan for implementation planning
- 🧠 Reflection: Constitution provides clear governance framework for backend development with emphasis on correctness, RESTful design, data ownership, modularity, and serverless optimization

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A (initial constitution creation)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Apply constitution principles to first feature specification
