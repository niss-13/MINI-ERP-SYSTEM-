
"""add must change password field

Revision ID: 8d9bbe34431a
Revises: 873ec082a167
"""

from alembic import op
import sqlalchemy as sa


revision = "8d9bbe34431a"
down_revision = "873ec082a167"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "must_change_password",
            sa.Boolean(),
            nullable=False,
            server_default=sa.true()
        )
    )

    op.alter_column(
        "users",
        "must_change_password",
        server_default=None
    )


def downgrade() -> None:
    op.drop_column("users", "must_change_password")
