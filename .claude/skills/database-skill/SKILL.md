---
name: database-skill
description: Design and manage databases including schema design, table creation, and migrations.
---

# Database Skill

## Instructions

1. **Schema Design**
   - Identify core entities and relationships
   - Normalize data to reduce redundancy
   - Define primary and foreign keys
   - Choose appropriate data types
   - Plan for future scalability

2. **Table Creation**
   - Create tables with clear naming conventions
   - Apply constraints (NOT NULL, UNIQUE)
   - Use indexes for performance-critical queries
   - Enforce referential integrity

3. **Relationships**
   - One-to-one relationships
   - One-to-many relationships
   - Many-to-many relationships with join tables
   - Cascading rules for updates and deletes

4. **Migrations**
   - Create versioned migration files
   - Apply and rollback schema changes safely
   - Keep migrations atomic and reversible
   - Never modify old migrations in production

5. **Seed Data**
   - Insert initial or test data
   - Create environment-specific seeds
   - Keep seeds idempotent

6. **Performance & Maintenance**
   - Add indexes strategically
   - Avoid over-indexing
   - Monitor query performance
   - Plan backup and restore strategies

## Best Practices
- Design schema before writing application code
- Prefer explicit schemas over dynamic structures
- Use migrations for every schema change
- Keep table and column names consistent
- Document schema decisions
- Assume the data will outlive the app

## Example Structure
```sql
-- users table
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- migration example
ALTER TABLE users
ADD COLUMN is_active BOOLEAN DEFAULT true;
