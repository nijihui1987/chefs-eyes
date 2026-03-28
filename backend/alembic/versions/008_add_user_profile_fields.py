"""add user profile fields: anonymous_name, nickname, real_name, position

Revision ID: 008
Revises: 007
Create Date: 2026-03-22 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '008'
down_revision: Union[str, None] = '007'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add anonymous_name column
    op.add_column('users',
        sa.Column('anonymous_name', sa.String(50), nullable=True))

    # Add nickname column
    op.add_column('users',
        sa.Column('nickname', sa.String(50), nullable=True))

    # Add real_name column
    op.add_column('users',
        sa.Column('real_name', sa.String(50), nullable=True))

    # Add position column
    op.add_column('users',
        sa.Column('position', sa.String(50), nullable=True))


def downgrade() -> None:
    op.drop_column('users', 'position')
    op.drop_column('users', 'real_name')
    op.drop_column('users', 'nickname')
    op.drop_column('users', 'anonymous_name')
