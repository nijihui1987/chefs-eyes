"""Add tasks table

Revision ID: 011
Revises: aa67bc89d8e5
Create Date: 2026-03-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '011'
down_revision: Union[str, None] = 'aa67bc89d8e5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'tasks',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('plugin_id', sa.String(100), nullable=False, index=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('status', sa.String(20, collation='utf8mb4_unicode_ci'), nullable=False, server_default='CREATED', index=True),
        sa.Column('step', sa.String(50, collation='utf8mb4_unicode_ci'), nullable=True),
        sa.Column('steps', mysql.JSON(), nullable=True),
        sa.Column('step_data', mysql.JSON(), nullable=True),
        sa.Column('step_history', mysql.JSON(), nullable=True),
        sa.Column('result', mysql.JSON(), nullable=True),
        sa.Column('error', sa.Text(collation='utf8mb4_unicode_ci'), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False),
        mysql_collate='utf8mb4_unicode_ci',
        mysql_default_charset='utf8mb4',
        mysql_engine='InnoDB'
    )


def downgrade() -> None:
    op.drop_table('tasks')