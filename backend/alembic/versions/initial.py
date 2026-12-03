"""Create employee table.

Revision ID: initial
Revises:
Create Date: 2024-01-01 00:00:00
"""

from alembic import op
import sqlalchemy as sa

revision = "initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "employee",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("phone", sa.Integer(), nullable=False),
        sa.Column("birthdate", sa.Date(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("employee")
