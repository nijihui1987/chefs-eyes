"""任务 Service"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.foundation.task.model import Task, TaskStatus
from app.foundation.task.repo import TaskRepository
from app.foundation.task.schema import TaskResponse, TaskListResponse


class EventBus:
    """简单的事件总线"""

    def __init__(self):
        self._handlers: dict[str, list] = {}

    def subscribe(self, event: str, handler):
        """订阅事件"""
        if event not in self._handlers:
            self._handlers[event] = []
        self._handlers[event].append(handler)

    def publish(self, event: str, data: dict):
        """发布事件"""
        if event in self._handlers:
            for handler in self._handlers[event]:
                handler(data)

    def unsubscribe(self, event: str, handler):
        """取消订阅"""
        if event in self._handlers:
            self._handlers[event].remove(handler)


# 全局事件总线实例
event_bus = EventBus()


class TaskService:
    """任务服务"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = TaskRepository(db)

    def _task_to_response(self, task: Task) -> TaskResponse:
        """Task 转 TaskResponse"""
        return TaskResponse(
            id=task.id,
            plugin_id=task.plugin_id,
            user_id=task.user_id,
            status=task.status,
            step=task.step,
            steps=task.steps,
            step_data=task.step_data,
            step_history=task.step_history,
            result=task.result,
            error=task.error,
            created_at=task.created_at,
            updated_at=task.updated_at,
        )

    def create_task(
        self,
        user_id: int,
        plugin_id: str,
        initial_data: Optional[dict] = None
    ) -> TaskResponse:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        task_data = {
            "id": task_id,
            "plugin_id": plugin_id,
            "user_id": user_id,
            "status": TaskStatus.CREATED.value,
            "step": None,
            "steps": None,
            "step_data": None,
            "step_history": None,
            "result": None,
            "error": None,
        }

        # 如果有初始数据，设置第一个步骤
        if initial_data:
            task_data["step_data"] = {"initial": initial_data}
            task_data["step_history"] = [{
                "step": "initial",
                "entered_at": datetime.now().isoformat(),
                "data": initial_data
            }]
            task_data["status"] = TaskStatus.PENDING.value

        task = self.repo.create(task_data)

        # 发布任务创建事件
        event_bus.publish("task:created", {"task_id": task_id, "user_id": user_id})

        return self._task_to_response(task)

    def get_task(self, task_id: str) -> TaskResponse:
        """获取任务详情"""
        task = self.repo.get_by_id(task_id)
        return self._task_to_response(task)

    def get_user_tasks(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None
    ) -> TaskListResponse:
        """获取用户任务列表（分页）"""
        tasks, total = self.repo.get_user_tasks(user_id, page, page_size, status)
        return TaskListResponse(
            tasks=[self._task_to_response(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
        )

    def advance_step(
        self,
        task_id: str,
        next_step: str,
        step_data: Optional[dict] = None
    ) -> TaskResponse:
        """推进到下一步骤

        自动将状态从 PENDING 改为 PROCESSING
        记录 step_history
        """
        task = self.repo.get_by_id(task_id)

        # 自动状态转换
        if task.status == TaskStatus.PENDING.value:
            task = self.repo.update_status(task_id, TaskStatus.PROCESSING.value)

        # 更新步骤
        task = self.repo.update_step(task_id, next_step, step_data)

        # 追加历史记录
        task = self.repo.append_history(task_id, next_step, step_data)

        # 发布步骤推进事件
        event_bus.publish("task:step_advanced", {
            "task_id": task_id,
            "step": next_step,
            "status": task.status
        })

        return self._task_to_response(task)

    def confirm_step(self, task_id: str, selected_data: dict) -> TaskResponse:
        """用户确认步骤，继续执行

        用于用户确认后选择数据（如选择背景图）后触发下一步
        """
        task = self.repo.get_by_id(task_id)

        # 将用户选择的数据合并到当前步骤数据
        current_step = task.step or "initial"
        if task.step_data is None:
            task.step_data = {}
        task.step_data[current_step] = {
            **(task.step_data.get(current_step) or {}),
            "selected": selected_data
        }

        # 更新任务
        task = self.repo.update_step(task_id, current_step, task.step_data[current_step])
        task = self.repo.append_history(task_id, f"{current_step}_confirmed", selected_data)

        # 发布用户确认事件
        event_bus.publish("task:step_confirmed", {
            "task_id": task_id,
            "step": current_step,
            "selected_data": selected_data
        })

        return self._task_to_response(task)

    def complete_task(self, task_id: str, result: dict) -> TaskResponse:
        """完成任务"""
        task = self.repo.get_by_id(task_id)
        task = self.repo.update_status(task_id, TaskStatus.COMPLETED.value)
        task = self.repo.set_result(task_id, result)

        # 发布任务完成事件
        event_bus.publish("task:completed", {
            "task_id": task_id,
            "result": result
        })

        return self._task_to_response(task)

    def fail_task(self, task_id: str, error: str) -> TaskResponse:
        """标记任务失败"""
        task = self.repo.get_by_id(task_id)
        task = self.repo.update_status(task_id, TaskStatus.FAILED.value)
        task = self.repo.set_error(task_id, error)

        # 发布任务失败事件
        event_bus.publish("task:failed", {
            "task_id": task_id,
            "error": error
        })

        return self._task_to_response(task)

    def cancel_task(self, task_id: str) -> TaskResponse:
        """取消任务"""
        task = self.repo.get_by_id(task_id)

        # 只能取消 CREATED 或 PENDING 状态的任务
        if task.status not in [TaskStatus.CREATED.value, TaskStatus.PENDING.value]:
            from app.core.exceptions import ValidationError
            raise ValidationError(f"无法取消状态为 {task.status} 的任务")

        task = self.repo.update_status(task_id, TaskStatus.CANCELLED.value)

        # 发布任务取消事件
        event_bus.publish("task:cancelled", {"task_id": task_id})

        return self._task_to_response(task)

    def delete_task(self, task_id: str) -> None:
        """删除任务"""
        self.repo.delete(task_id)

    def set_steps_definition(self, task_id: str, steps: list[str]) -> TaskResponse:
        """设置步骤定义列表"""
        task = self.repo.update_steps_definition(task_id, steps)
        return self._task_to_response(task)