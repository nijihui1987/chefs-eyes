"""fix email nullable

Revision ID: 004
Revises: 003
Create Date: 2026-03-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 修改 email 字段为 nullable（注册时 email 可选）
    op.alter_column('users', 'email', existing_type=sa.String(length=255),
                    nullable=True, existing_server_default=None)


def downgrade() -> None:
    op.alter_column('users', 'email', existing_type=sa.String(length=255),
                    nullable=False, existing_server_default=None)
