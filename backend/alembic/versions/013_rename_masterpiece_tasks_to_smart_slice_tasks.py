"""Rename masterpiece_tasks to smart_slice_tasks

Revision ID: 013_rename_masterpiece_to_smart_slice
Revises:
Create Date: 2026-03-28

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '013_rename_masterpiece_to_smart_slice'
down_revision = None  # 或上一个迁移的 revision ID
branch_labels = None
depends_on = None


def upgrade() -> None:
    """重命名 masterpiece_tasks 表为 smart_slice_tasks"""
    op.rename_table('masterpiece_tasks', 'smart_slice_tasks')


def downgrade() -> None:
    """将 smart_slice_tasks 表改回 masterpiece_tasks"""
    op.rename_table('smart_slice_tasks', 'masterpiece_tasks')
