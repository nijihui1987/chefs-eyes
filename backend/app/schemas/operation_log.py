"""操作日志 Schema"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class OperationLogCreate(BaseModel):
    """创建操作日志请求"""
    user_id: int
    action: str
    target: str
    description: Optional[str] = None


class OperationLogItem(BaseModel):
    """操作日志项"""
    id: int
    user_id: int
    action: str
    target: str
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class OperationLogListResponse(BaseModel):
    """操作日志列表响应"""
    logs: List[OperationLogItem]
    total: int
    page: int
    page_size: int