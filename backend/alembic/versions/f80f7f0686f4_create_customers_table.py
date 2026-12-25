"""create customers table

Revision ID: f80f7f0686f4
Revises: bf492c59d781
Create Date: 2026-12-25 12:44:12.216279

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f80f7f0686f4'
down_revision: Union[str, Sequence[str], None] = 'bf492c59d781'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the customers table."""

    op.create_table(
        "customers",

        # Primary key
        sa.Column("id", sa.Integer(), nullable=False),

        # Customer information
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("phone", sa.String(), nullable=False),
        sa.Column("address", sa.Text(), nullable=True),

        # Primary key constraint
        sa.PrimaryKeyConstraint("id"),

        # Email must be unique when provided
        sa.UniqueConstraint("email")
    )

    # Create an index on the ID column
    op.create_index(
        op.f("ix_customers_id"),
        "customers",
        ["id"],
        unique=False
    )


def downgrade() -> None:
    """Remove the customers table."""

    # Remove the index first
    op.drop_index(op.f("ix_customers_id"), table_name="customers")

    # Then remove the table
    op.drop_table("customers")
