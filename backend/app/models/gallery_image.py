"""图库数据模型"""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class GalleryImage(Base):
    """用户图库图片表"""

    __tablename__ = "gallery_images"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True
    )  # 'original' / 'generated'
    task_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    dish_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    deleted: Mapped[bool] = mapped_column(default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<GalleryImage {self.id}>"
