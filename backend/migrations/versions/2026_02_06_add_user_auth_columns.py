"""Add missing auth columns to users table.

Revision ID: 2026_02_06_add_user_auth_columns
Revises: 3d342e92da01
Create Date: 2026-02-06 12:00:00.000000
"""
from typing import Sequence, Union

from alembic import op

# revision identifiers
revision: str = "2026_02_06_add_user_auth_columns"
down_revision: Union[str, None] = "3d342e92da01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Use IF NOT EXISTS to avoid failing on already-correct schemas
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS name VARCHAR(255)")
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255)")
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE NOT NULL")


def downgrade() -> None:
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS is_active")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS password_hash")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS name")
