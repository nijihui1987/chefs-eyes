"""change_is_active_to_boolean

Revision ID: e7b7f424fe61
Revises: 008
Create Date: 2026-03-22 18:41:08.862169

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = 'e7b7f424fe61'
down_revision: Union[str, None] = '008'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Only change is_active from Integer to Boolean
    op.alter_column('users', 'is_active',
               existing_type=mysql.INTEGER(display_width=11),
               type_=sa.Boolean(),
               existing_nullable=False)


def downgrade() -> None:
    op.alter_column('users', 'is_active',
               existing_type=sa.Boolean(),
               type_=mysql.INTEGER(display_width=11),
               existing_nullable=False)