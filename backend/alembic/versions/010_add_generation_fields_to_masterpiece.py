"""add generation fields to masterpiece tasks

Revision ID: 010
Revises: eda356da177c
Create Date: 2026-03-24 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '010'
down_revision: Union[str, None] = 'add_background_images'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Only add the two missing columns to masterpiece_tasks
    op.add_column('masterpiece_tasks',
        sa.Column('generation_progress', sa.Text, nullable=True))
    op.add_column('masterpiece_tasks',
        sa.Column('generated_images_detail', sa.Text, nullable=True))


def downgrade() -> None:
    op.drop_column('masterpiece_tasks', 'generated_images_detail')
    op.drop_column('masterpiece_tasks', 'generation_progress')