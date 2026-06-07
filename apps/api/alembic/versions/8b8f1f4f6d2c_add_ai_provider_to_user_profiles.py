"""add ai provider to user profiles

Revision ID: 8b8f1f4f6d2c
Revises: a44a865194fd
Create Date: 2026-06-04 12:20:00.000000
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "8b8f1f4f6d2c"
down_revision = "a44a865194fd"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user_profiles",
        sa.Column("ai_provider", sa.Text(), server_default=sa.text("'auto'"), nullable=False),
    )
    op.create_check_constraint(
        "ck_user_profiles_ai_provider",
        "user_profiles",
        "ai_provider IN ('auto', 'gemini', 'openrouter', 'zai')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_user_profiles_ai_provider", "user_profiles", type_="check")
    op.drop_column("user_profiles", "ai_provider")
