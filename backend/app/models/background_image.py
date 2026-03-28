"""背景图模型"""
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class VectorStatus(str):
    """向量状态"""
    PENDING = "pending"
    COMPLETED = "completed"


class BackgroundImage(Base):
    """背景图表"""

    __tablename__ = "background_images"

    id: Mapped[str] = mapped_column(
        String(50), primary_key=True, comment="图片编号"
    )
    image_url: Mapped[str] = mapped_column(
        Text, nullable=False, comment="OSS 图片 URL"
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=False, comment="LLM 生成的描述文本"
    )
    vector_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="Qdrant 向量 ID"
    )
    vector_status: Mapped[str] = mapped_column(
        String(20), default=VectorStatus.PENDING, comment="向量状态"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<BackgroundImage {self.id}>"
