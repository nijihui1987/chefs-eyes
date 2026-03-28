"""任务 Repository"""
from datetime import datetime
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.foundation.task.model import Task, TaskStatus


class TaskRepository:
    """任务数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, task_data: dict) -> Task:
        """创建任务"""
        task = Task(**task_data)
        self.db.add(task)
        self.db.flush()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: str) -> Task:
        """根据 ID 获取任务"""
        result = self.db.execute(select(Task).where(Task.id == task_id))
        task = result.scalar_one_or_none()
        if not task:
            raise NotFoundError(f"任务 ID {task_id} 不存在")
        return task

    def get_user_tasks(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
    ) -> tuple[list[Task], int]:
        """获取用户任务列表（分页）"""
        query = select(Task).where(Task.user_id == user_id)

        if status:
            query = query.where(Task.status == status)

        # 统计总数
        count_query = select(func.count(Task.id)).where(Task.user_id == user_id)
        if status:
            count_query = count_query.where(Task.status == status)
        total = self.db.execute(count_query).scalar_one()

        # 分页查询
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size).order_by(Task.created_at.desc())
        result = self.db.execute(query)
        tasks = list(result.scalars().all())

        return tasks, total

    def update_status(self, task_id: str, status: str) -> Task:
        """更新任务状态"""
        task = self.get_by_id(task_id)
        task.status = status
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task

    def update_step(
        self,
        task_id: str,
        step: str,
        step_data: Optional[dict] = None
    ) -> Task:
        """更新任务步骤"""
        task = self.get_by_id(task_id)
        task.step = step
        if step_data is not None:
            if task.step_data is None:
                task.step_data = {}
            task.step_data[step] = step_data
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task

    def append_history(
        self,
        task_id: str,
        step: str,
        data: Optional[dict] = None
    ) -> Task:
        """追加步骤历史记录"""
        task = self.get_by_id(task_id)
        if task.step_history is None:
            task.step_history = []
        task.step_history.append({
            "step": step,
            "entered_at": datetime.now().isoformat(),
            "data": data or {}
        })
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_result(self, task_id: str, result: dict) -> Task:
        """设置任务结果"""
        task = self.get_by_id(task_id)
        task.result = result
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task

    def set_error(self, task_id: str, error: str) -> Task:
        """设置任务错误"""
        task = self.get_by_id(task_id)
        task.error = error
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task

    def delete(self, task_id: str) -> None:
        """删除任务"""
        task = self.get_by_id(task_id)
        self.db.delete(task)
        self.db.flush()

    def update_steps_definition(self, task_id: str, steps: list[str]) -> Task:
        """更新步骤定义列表"""
        task = self.get_by_id(task_id)
        task.steps = steps
        task.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(task)
        return task