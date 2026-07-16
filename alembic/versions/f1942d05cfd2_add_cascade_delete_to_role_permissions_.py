"""Add cascade delete to role_permissions foreign key

Revision ID: f1942d05cfd2
Revises: 7dce0c9fde02
Create Date: 2026-07-15 17:50:15.102961

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f1942d05cfd2'
down_revision: Union[str, Sequence[str], None] = '7dce0c9fde02'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # Update role_id foreign key
    op.drop_constraint(
        "role_permissions_role_id_fkey",
        "role_permissions",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "role_permissions_role_id_fkey",
        "role_permissions",
        "roles",
        ["role_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # Update permission_id foreign key
    op.drop_constraint(
        "role_permissions_permission_id_fkey",
        "role_permissions",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "role_permissions_permission_id_fkey",
        "role_permissions",
        "permissions",
        ["permission_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade():
    # Revert role_id foreign key
    op.drop_constraint(
        "role_permissions_role_id_fkey",
        "role_permissions",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "role_permissions_role_id_fkey",
        "role_permissions",
        "roles",
        ["role_id"],
        ["id"],
    )

    # Revert permission_id foreign key
    op.drop_constraint(
        "role_permissions_permission_id_fkey",
        "role_permissions",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "role_permissions_permission_id_fkey",
        "role_permissions",
        "permissions",
        ["permission_id"],
        ["id"],
    )