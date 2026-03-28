"""Add deleted field to masterpiece_tasks

Revision ID: 3fc1a030ceb3
Revises: fb3efdd352a2
Create Date: 2026-03-25 15:42:56.701234

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '3fc1a030ceb3'
down_revision: Union[str, None] = 'fb3efdd352a2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('masterpiece_tasks', sa.Column('deleted', sa.Boolean(), nullable=False, server_default='0'))
    op.create_index(op.f('ix_masterpiece_tasks_deleted'), 'masterpiece_tasks', ['deleted'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_masterpiece_tasks_deleted'), table_name='masterpiece_tasks')
    op.drop_column('masterpiece_tasks', 'deleted')
