"""add masterpiece task fields

Revision ID: 009
Revises: e7b7f424fe61
Create Date: 2026-03-23 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '009'
down_revision: Union[str, None] = 'e7b7f424fe61'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to masterpiece_tasks
    op.add_column('masterpiece_tasks',
        sa.Column('recognized_data', sa.Text, nullable=True))
    op.add_column('masterpiece_tasks',
        sa.Column('selected_backgrounds', sa.Text, default='[]'))
    op.add_column('masterpiece_tasks',
        sa.Column('task_type', sa.String(20), default='auto'))
    op.add_column('masterpiece_tasks',
        sa.Column('coin_cost', sa.Float, default=0.0))


def downgrade() -> None:
    op.drop_column('masterpiece_tasks', 'coin_cost')
    op.drop_column('masterpiece_tasks', 'task_type')
    op.drop_column('masterpiece_tasks', 'selected_backgrounds')
    op.drop_column('masterpiece_tasks', 'recognized_data')
