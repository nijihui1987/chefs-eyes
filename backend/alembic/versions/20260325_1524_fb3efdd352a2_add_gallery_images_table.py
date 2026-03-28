"""Add gallery_images table

Revision ID: fb3efdd352a2
Revises: 010
Create Date: 2026-03-25 15:24:17.933322

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'fb3efdd352a2'
down_revision: Union[str, None] = '010'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('gallery_images',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('url', sa.Text(), nullable=False),
    sa.Column('type', sa.String(length=20), nullable=False),
    sa.Column('task_id', sa.String(length=36), nullable=False),
    sa.Column('dish_name', sa.String(length=100), nullable=True),
    sa.Column('deleted', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_gallery_images_deleted'), 'gallery_images', ['deleted'], unique=False)
    op.create_index(op.f('ix_gallery_images_task_id'), 'gallery_images', ['task_id'], unique=False)
    op.create_index(op.f('ix_gallery_images_type'), 'gallery_images', ['type'], unique=False)
    op.create_index(op.f('ix_gallery_images_user_id'), 'gallery_images', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_gallery_images_user_id'), table_name='gallery_images')
    op.drop_index(op.f('ix_gallery_images_type'), table_name='gallery_images')
    op.drop_index(op.f('ix_gallery_images_task_id'), table_name='gallery_images')
    op.drop_index(op.f('ix_gallery_images_deleted'), table_name='gallery_images')
    op.drop_table('gallery_images')
