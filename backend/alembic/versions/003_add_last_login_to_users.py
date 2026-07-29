"""add last_login column to users table

Revision ID: 003
Revises: 002
Create Date: 2026-07-22 00:00:00.000000

Adds the last_login column that exists on the User ORM model but was
omitted from the initial 002_add_users_table migration.
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'users',
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('users', 'last_login')

# Made with Bob
