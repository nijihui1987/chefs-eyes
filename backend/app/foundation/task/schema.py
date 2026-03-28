"""任务 Schema"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.foundation.task.model import TaskStatus


class TaskCreate(BaseModel):
    """创建任务请求"""
    plugin_id: str = Field(..., min_length=1, max_length=100, description="插件标识")
    initial_data: Optional[dict] = Field(default=None, description="初始数据")


class TaskStepData(BaseModel):
    """任务步骤数据"""
    recognizing: Optional[dict] = None
    matching: Optional[dict] = None
    generating: Optional[dict] = None


class TaskStepHistoryItem(BaseModel):
    """步骤历史记录项"""
    step: str
    entered_at: str
    data: Optional[dict] = None


class TaskResponse(BaseModel):
    """任务响应"""
    id: str
    plugin_id: str
    user_id: int
    status: str
    step: Optional[str] = None
    steps: Optional[list[str]] = None
    step_data: Optional[dict] = None
    step_history: Optional[list[dict]] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """任务列表响应（分页）"""
    tasks: list[TaskResponse]
    total: int
    page: int
    page_size: int


class TaskConfirmRequest(BaseModel):
    """用户确认步骤请求"""
    selected_data: dict = Field(..., description="用户选择的数据")


class TaskAdvanceRequest(BaseModel):
    """推进步骤请求"""
    next_step: str = Field(..., description="下一步骤名称")
    step_data: Optional[dict] = Field(default=None, description="步骤数据")


class TaskCompleteRequest(BaseModel):
    """完成任务请求"""
    result: dict = Field(..., description="任务结果")


class TaskFailRequest(BaseModel):
    """任务失败请求"""
    error: str = Field(..., description="错误信息")