"""add user profile fields

Revision ID: 003
Revises: 002
Create Date: 2026-03-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 修改 email 字段为 nullable（注册时 email 可选）
    op.alter_column('users', 'email', existing_type=sa.String(length=255),
                    nullable=True, existing_server_default=None)

    # 新增 phone 字段 (可选，唯一索引)
    op.add_column('users',
        sa.Column('phone', sa.String(length=20), nullable=True))
    op.create_index('ix_users_phone', 'users', ['phone'], unique=True)

    # 新增 avatar 字段
    op.add_column('users',
        sa.Column('avatar', sa.String(length=500), nullable=False,
                  server_default='/static/images/default_avatar.svg'))

    # 新增 company_name 字段
    op.add_column('users',
        sa.Column('company_name', sa.String(length=100), nullable=True))

    # 新增 notes 字段
    op.add_column('users',
        sa.Column('notes', sa.Text(), nullable=True))

    # 新增 parent_user_id 字段 (自关联)
    op.add_column('users',
        sa.Column('parent_user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_users_parent_user_id', 'users', ['parent_user_id'])


def downgrade() -> None:
    op.drop_index('ix_users_parent_user_id', 'users')
    op.drop_column('users', 'parent_user_id')
    op.drop_column('users', 'notes')
    op.drop_column('users', 'company_name')
    op.drop_column('users', 'avatar')
    op.drop_index('ix_users_phone', 'users')
    op.drop_column('users', 'phone')
