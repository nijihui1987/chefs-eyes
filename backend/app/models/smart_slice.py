"""智能成片任务模型"""
import json
import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SmartSliceTaskStatus(str, Enum):
    """智能成片任务状态"""
    PENDING = "pending"
    RECOGNIZING = "recognizing"
    MATCHING = "matching"
    GENERATING = "generating"
    PENDING_SELECT = "pending_select"
    PENDING_CONSUME = "pending_consume"  # 等待消费确认
    ENHANCING = "enhancing"
    PENDING_AUDIT = "pending_audit"
    DONE = "done"
    FAILED = "failed"


class SmartSliceTask(Base):
    """智能成片任务表"""

    __tablename__ = "smart_slice_tasks"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    dish_name: Mapped[str] = mapped_column(String(100), nullable=False)

    # JSON 存储
    recognized_items: Mapped[str] = mapped_column(Text, default="[]")
    generated_images: Mapped[str] = mapped_column(Text, default="[]")  # 简单 URL 列表（向后兼容）
    generated_images_detail: Mapped[str] = mapped_column(Text, default="[]")  # 详细状态列表
    selected_images: Mapped[str] = mapped_column(Text, default="[]")
    hd_images: Mapped[str] = mapped_column(Text, default="[]")

    # 生成进度（新增）
    generation_progress: Mapped[str] = mapped_column(Text, default="{}")  # {"current": 0, "total": 0, "message": ""}

    status: Mapped[str] = mapped_column(
        String(20), default=SmartSliceTaskStatus.PENDING.value, index=True
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # 新增字段
    recognized_data: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON 完整识别结果
    selected_backgrounds: Mapped[str] = mapped_column(Text, default="[]")  # 选中的背景图 URL 列表
    task_type: Mapped[str] = mapped_column(String(20), default="auto")  # auto=自动匹配, manual=手动选择
    coin_cost: Mapped[float] = mapped_column(default=0.0)  # 消耗积分

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    deleted: Mapped[bool] = mapped_column(default=False, index=True)

    # 关系
    user: Mapped["User"] = relationship("User", backref="smart_slice_tasks")

    def __repr__(self):
        return f"<SmartSliceTask {self.id}>"

    def get_recognized_items(self) -> list[str]:
        """获取识别出的食材列表"""
        import json
        try:
            return json.loads(self.recognized_items)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_recognized_items(self, items: list[str]) -> None:
        """设置识别出的食材列表"""
        import json
        self.recognized_items = json.dumps(items, ensure_ascii=False)

    def get_generated_images(self) -> list[str]:
        """获取生成的图片列表"""
        import json
        try:
            return json.loads(self.generated_images)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_generated_images(self, images: list[str]) -> None:
        """设置生成的图片列表"""
        import json
        self.generated_images = json.dumps(images, ensure_ascii=False)

    def get_selected_images(self) -> list[str]:
        """获取用户选择的图片列表"""
        import json
        try:
            return json.loads(self.selected_images)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_selected_images(self, images: list[str]) -> None:
        """设置用户选择的图片列表"""
        import json
        self.selected_images = json.dumps(images, ensure_ascii=False)

    def get_hd_images(self) -> list[str]:
        """获取高清处理后的图片列表"""
        import json
        try:
            return json.loads(self.hd_images)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_hd_images(self, images: list[str]) -> None:
        """设置高清处理后的图片列表"""
        import json
        self.hd_images = json.dumps(images, ensure_ascii=False)

    def get_recognized_data(self) -> dict:
        """获取完整识别结果"""
        import json
        if not self.recognized_data:
            return {}
        try:
            return json.loads(self.recognized_data)
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_recognized_data(self, data: dict) -> None:
        """设置完整识别结果"""
        import json
        self.recognized_data = json.dumps(data, ensure_ascii=False)

    def get_selected_backgrounds(self) -> list[str]:
        """获取选中的背景图 URL 列表"""
        import json
        try:
            return json.loads(self.selected_backgrounds)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_selected_backgrounds(self, urls: list[str]) -> None:
        """设置选中的背景图 URL 列表"""
        import json
        self.selected_backgrounds = json.dumps(urls, ensure_ascii=False)

    # ============== 生成进度相关方法 ==============

    def get_generation_progress(self) -> dict:
        """获取生成进度"""
        if not self.generation_progress:
            return {"current": 0, "total": 0, "message": ""}
        try:
            return json.loads(self.generation_progress)
        except (json.JSONDecodeError, TypeError):
            return {"current": 0, "total": 0, "message": ""}

    def set_generation_progress(self, current: int, total: int, message: str = "") -> None:
        """设置生成进度"""
        self.generation_progress = json.dumps({
            "current": current,
            "total": total,
            "message": message or f"正在生成第 {current} 张，共 {total} 张"
        }, ensure_ascii=False)

    # ============== 生成图片详细状态 ==============

    def get_generated_images_detail(self) -> list:
        """获取生成图片详细状态列表"""
        try:
            return json.loads(self.generated_images_detail)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_generated_images_detail(self, images: list) -> None:
        """设置生成图片详细状态列表"""
        self.generated_images_detail = json.dumps(images, ensure_ascii=False)

    def init_generated_images_detail(self, total: int) -> None:
        """初始化生成图片详细状态列表"""
        images = [
            {"index": i, "url": None, "status": "pending", "error": None}
            for i in range(total)
        ]
        self.set_generated_images_detail(images)

    def update_generated_image_status(
        self,
        index: int,
        url: Optional[str] = None,
        status: str = "pending",
        error: Optional[str] = None
    ) -> None:
        """更新单张生成图片的状态"""
        images = self.get_generated_images_detail()
        if 0 <= index < len(images):
            images[index]["url"] = url
            images[index]["status"] = status
            images[index]["error"] = error
            self.set_generated_images_detail(images)

    def get_success_images(self) -> list[dict]:
        """获取成功的图片列表"""
        images = self.get_generated_images_detail()
        return [img for img in images if img.get("status") == "success" and img.get("url")]

    def get_success_count(self) -> int:
        """获取成功图片数量"""
        return len(self.get_success_images())

    def get_failed_count(self) -> int:
        """获取失败图片数量"""
        images = self.get_generated_images_detail()
        return len([img for img in images if img.get("status") == "failed"])

    def soft_delete(self) -> None:
        """标记任务为已删除"""
        self.deleted = True

    def restore(self) -> None:
        """恢复任务"""
        self.deleted = False
