"""任务模型"""
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TaskStatus(str, Enum):
    """任务状态枚举"""
    CREATED = "CREATED"
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class Task(Base):
    """任务表"""

    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    plugin_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # 基础状态
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=TaskStatus.CREATED.value,
        index=True
    )

    # 插件扩展
    step: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    steps: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    step_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    step_history: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    result: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def __repr__(self):
        return f"<Task {self.id} [{self.status}]>"

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "plugin_id": self.plugin_id,
            "user_id": self.user_id,
            "status": self.status,
            "step": self.step,
            "steps": self.steps,
            "step_data": self.step_data,
            "step_history": self.step_history,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }