"""add_background_images table

Revision ID: add_background_images
Revises: 009
Create Date: 2026-03-23 14:46:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'add_background_images'
down_revision: Union[str, None] = '009'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'background_images',
        sa.Column('id', sa.String(50), primary_key=True, comment='图片编号'),
        sa.Column('image_url', sa.Text, nullable=False, comment='OSS 图片 URL'),
        sa.Column('description', sa.Text, nullable=False, comment='LLM 生成的描述文本'),
        sa.Column('vector_id', sa.String(100), nullable=True, comment='Qdrant 向量 ID'),
        sa.Column('vector_status', sa.String(20), server_default='pending', nullable=False, comment='向量状态'),
        sa.Column('created_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('background_images')
