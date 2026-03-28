"""智能成片 Repository"""
import json
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationError
from app.models.smart_slice import SmartSliceTask


class SmartSliceRepository:
    """智能成片任务数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: int,
        image_url: str,
        dish_name: str,
        recognized_items: list[str] = None,
    ) -> SmartSliceTask:
        """创建任务"""
        task = SmartSliceTask(
            user_id=user_id,
            image_url=image_url,
            dish_name=dish_name,
            recognized_items=json.dumps(recognized_items or [], ensure_ascii=False),
        )
        self.db.add(task)
        self.db.flush()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: str) -> SmartSliceTask:
        """根据 ID 获取任务"""
        result = self.db.execute(
            select(SmartSliceTask).where(SmartSliceTask.id == task_id)
        )
        task = result.scalar_one_or_none()
        if not task:
            raise NotFoundError(f"任务 ID {task_id} 不存在")
        return task

    def get_by_id_and_user(self, task_id: str, user_id: int, include_deleted: bool = False) -> SmartSliceTask:
        """根据 ID 和用户 ID 获取任务（验证任务所属）"""
        query = select(SmartSliceTask).where(
            SmartSliceTask.id == task_id,
            SmartSliceTask.user_id == user_id
        )
        if not include_deleted:
            query = query.where(SmartSliceTask.deleted == False)
        result = self.db.execute(query)
        task = result.scalar_one_or_none()
        if not task:
            raise NotFoundError(f"任务 ID {task_id} 不存在或无权访问")
        return task

    def get_by_id_for_polling(self, task_id: str) -> SmartSliceTask:
        """根据 ID 获取任务（轮询用，不校验用户）"""
        result = self.db.execute(
            select(SmartSliceTask).where(SmartSliceTask.id == task_id)
        )
        task = result.scalar_one_or_none()
        if not task:
            raise NotFoundError(f"任务 ID {task_id} 不存在")
        return task

    def get_list_by_user(
        self,
        user_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
        include_deleted: bool = False,
    ) -> tuple[list[SmartSliceTask], int]:
        """获取用户任务列表"""
        query = select(SmartSliceTask).where(SmartSliceTask.user_id == user_id)

        # 默认不显示已删除的任务
        if not include_deleted:
            query = query.where(SmartSliceTask.deleted == False)

        if status:
            query = query.where(SmartSliceTask.status == status)

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar() or 0

        # 分页查询
        query = query.order_by(SmartSliceTask.created_at.desc()).offset(skip).limit(limit)
        result = self.db.execute(query)
        tasks = list(result.scalars().all())

        return tasks, total

    def update(self, task_id: str, **kwargs) -> SmartSliceTask:
        """更新任务"""
        task = self.get_by_id(task_id)

        for key, value in kwargs.items():
            if value is not None and hasattr(task, key):
                setattr(task, key, value)

        self.db.flush()
        self.db.refresh(task)
        return task

    def update_status(
        self,
        task_id: str,
        status: str,
        error_message: Optional[str] = None,
    ) -> SmartSliceTask:
        """更新任务状态"""
        task = self.get_by_id(task_id)
        task.status = status
        if error_message:
            task.error_message = error_message
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_recognized_items(self, task_id: str, items: list[str]) -> SmartSliceTask:
        """设置识别出的食材"""
        task = self.get_by_id(task_id)
        task.recognized_items = json.dumps(items, ensure_ascii=False)
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_generated_images(self, task_id: str, images: list[str]) -> SmartSliceTask:
        """设置生成的图片"""
        task = self.get_by_id(task_id)
        task.generated_images = json.dumps(images, ensure_ascii=False)
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_selected_images(self, task_id: str, images: list[str]) -> SmartSliceTask:
        """设置用户选择的图片"""
        task = self.get_by_id(task_id)
        task.selected_images = json.dumps(images, ensure_ascii=False)
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_hd_images(self, task_id: str, images: list[str]) -> SmartSliceTask:
        """设置高清处理后的图片"""
        task = self.get_by_id(task_id)
        task.hd_images = json.dumps(images, ensure_ascii=False)
        self.db.flush()
        self.db.refresh(task)
        return task

    def mark_completed(self, task_id: str) -> SmartSliceTask:
        """标记任务完成"""
        task = self.get_by_id(task_id)
        from datetime import datetime, timezone
        task.status = "done"
        task.completed_at = datetime.now(timezone.utc)
        self.db.flush()
        self.db.refresh(task)
        return task

    def delete(self, task_id: str, user_id: int) -> None:
        """删除任务（软删除，只能删除自己的任务）"""
        task = self.get_by_id_and_user(task_id, user_id)
        task.deleted = True
        self.db.flush()

    def restore(self, task_id: str) -> None:
        """恢复任务（Admin 恢复已删除的任务，不校验用户）"""
        task = self.get_by_id(task_id)
        if not task.deleted:
            # 任务未删除，无需恢复
            return
        task.deleted = False
        self.db.flush()

    def get_by_id_or_none(self, task_id: str) -> Optional[SmartSliceTask]:
        """根据 ID 获取任务，如果不存在返回 None（不抛异常）"""
        result = self.db.execute(
            select(SmartSliceTask).where(SmartSliceTask.id == task_id)
        )
        return result.scalar_one_or_none()

    def get_pending_tasks(self, statuses: list[str], limit: int) -> list[SmartSliceTask]:
        """获取待处理任务（根据状态列表）"""
        result = self.db.execute(
            select(SmartSliceTask).where(
                SmartSliceTask.status.in_(statuses),
                SmartSliceTask.deleted == False
            ).limit(limit)
        )
        return list(result.scalars().all())

    def get_pending_audit_tasks(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[SmartSliceTask], int]:
        """获取待审核任务列表（Admin）"""
        query = select(SmartSliceTask).where(
            SmartSliceTask.status == SmartSliceTaskStatus.PENDING_AUDIT.value,
            SmartSliceTask.deleted == False
        )

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.execute(count_query).scalar() or 0

        # 分页查询
        skip = (page - 1) * page_size
        query = query.order_by(SmartSliceTask.created_at.desc()).offset(skip).limit(page_size)
        result = self.db.execute(query)
        tasks = list(result.scalars().all())

        return tasks, total

    def approve_task(self, task_id: str) -> SmartSliceTask:
        """通过任务审核"""
        task = self.get_by_id(task_id)
        if task.status != SmartSliceTaskStatus.PENDING_AUDIT.value:
            raise ValidationError(f"任务状态不是待审核，当前状态: {task.status}")
        task.status = SmartSliceTaskStatus.DONE.value
        from datetime import datetime, timezone
        task.completed_at = datetime.now(timezone.utc)
        self.db.flush()
        self.db.refresh(task)
        return task

    def reject_task(self, task_id: str, reason: str) -> SmartSliceTask:
        """拒绝任务审核"""
        task = self.get_by_id(task_id)
        if task.status != SmartSliceTaskStatus.PENDING_AUDIT.value:
            raise ValidationError(f"任务状态不是待审核，当前状态: {task.status}")
        task.status = SmartSliceTaskStatus.FAILED.value
        task.error_message = reason
        self.db.flush()
        self.db.refresh(task)
        return task
