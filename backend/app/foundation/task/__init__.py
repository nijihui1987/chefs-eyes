"""任务队列模块

提供通用任务队列和状态机引擎。
"""
from app.foundation.task.model import Task, TaskStatus
from app.foundation.task.schema import (
    TaskCreate,
    TaskResponse,
    TaskListResponse,
    TaskConfirmRequest,
    TaskAdvanceRequest,
    TaskCompleteRequest,
    TaskFailRequest,
)
from app.foundation.task.repo import TaskRepository
from app.foundation.task.service import TaskService, event_bus
from app.foundation.task.api import router as task_router

__all__ = [
    # Model
    "Task",
    "TaskStatus",
    # Schema
    "TaskCreate",
    "TaskResponse",
    "TaskListResponse",
    "TaskConfirmRequest",
    "TaskAdvanceRequest",
    "TaskCompleteRequest",
    "TaskFailRequest",
    # Repository
    "TaskRepository",
    # Service
    "TaskService",
    "event_bus",
    # Router
    "task_router",
]