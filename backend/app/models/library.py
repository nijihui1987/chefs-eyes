"""图库数据模型"""
import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class VectorStatus(str, Enum):
    """向量状态枚举"""
    PENDING = "pending"                    # 待处理
    PENDING_TAGS = "pending_tags"         # 待生成标签
    PENDING_VECTOR = "pending_vector"      # 待向量化
    READY = "ready"                       # 完成
    FAILED = "failed"                     # 失败


class LibraryImage(Base):
    """图库图片表"""

    __tablename__ = "library_images"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    url: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[str] = mapped_column(Text, default="[]")  # JSON 数组存储
    vector_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=VectorStatus.PENDING_TAGS.value
    )
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<LibraryImage {self.id}>"

    def get_tags(self) -> list[str]:
        """获取标签列表"""
        import json
        if not self.tags:
            return []
        try:
            return json.loads(self.tags)
        except json.JSONDecodeError:
            return []

    def set_tags(self, tags: list[str]) -> None:
        """设置标签列表"""
        import json
        self.tags = json.dumps(tags, ensure_ascii=False)