"""make users is_active not nullable

Revision ID: c54686e03382
Revises: 4972b7a75f18
Create Date: 2026-07-16 13:51:55.254255

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c54686e03382'
down_revision: Union[str, Sequence[str], None] = '4972b7a75f18'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        sa.text("UPDATE users SET is_active = TRUE WHERE is_active IS NULL")
    )

    op.alter_column(
        "users",
        "is_active",
        existing_type=sa.Boolean(),
        nullable=False,
        existing_nullable=True,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "users",
        "is_active",
        existing_type=sa.Boolean(),
        nullable=True,
        existing_nullable=False,
    )
