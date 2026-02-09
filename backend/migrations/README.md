# Database Migrations

This directory contains database migration scripts for the MCP Server and Task Tools.

## Migration Scripts

Migration scripts should be created using Alembic. Each migration script should:

1. Contain the necessary changes to upgrade the database schema
2. Include appropriate downgrades to revert the changes
3. Be named with a timestamp and descriptive name

## Creating New Migrations

To create a new migration:

```bash
cd backend
alembic revision --autogenerate -m "Descriptive migration message"
```

## Running Migrations

To apply all pending migrations:

```bash
cd backend
alembic upgrade head
```

To downgrade to a specific revision:

```bash
cd backend
alembic downgrade <revision-id>
```

## Migration Configuration

The alembic configuration is defined in `alembic.ini` and connects to the database specified in your environment configuration.