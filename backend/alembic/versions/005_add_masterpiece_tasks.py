"""add masterpiece tasks table

Revision ID: 005
Revises: 004
Create Date: 2026-03-22 01:56:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'masterpiece_tasks',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('image_url', sa.Text, nullable=False),
        sa.Column('dish_name', sa.String(100), nullable=False),
        sa.Column('recognized_items', sa.Text, default='[]'),
        sa.Column('generated_images', sa.Text, default='[]'),
        sa.Column('selected_images', sa.Text, default='[]'),
        sa.Column('hd_images', sa.Text, default='[]'),
        sa.Column('status', sa.String(20), default='pending', index=True),
        sa.Column('error_message', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('completed_at', sa.DateTime, nullable=True),
        mysql_collate='utf8mb4_unicode_ci',
        mysql_default_charset='utf8mb4',
        mysql_engine='InnoDB'
    )


def downgrade() -> None:
    op.drop_table('masterpiece_tasks')
