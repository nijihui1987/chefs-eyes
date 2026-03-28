"""智能成片插件 Schema

定义插件 API 使用的请求和响应模型
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SmartSliceTaskCreate(BaseModel):
    """创建智能成片任务"""

    image_url: str = Field(..., description="原始菜品图片 URL")
    style: Optional[str] = Field(None, description="风格选择")


class SmartSliceTaskResponse(BaseModel):
    """智能成片任务响应"""

    task_id: str
    status: str
    step: str
    step_data: dict
    result: Optional[dict] = None

    model_config = {"from_attributes": True}


class ConfirmStepRequest(BaseModel):
    """确认步骤请求"""

    selected_background_id: str = Field(..., description="选中的背景图 ID")


class ConfirmStepResponse(BaseModel):
    """确认步骤响应"""

    task_id: str
    status: str
    step: str
    message: str = ""


class PluginConfigResponse(BaseModel):
    """插件配置响应"""

    plugin_id: str
    plugin_name: str
    version: str
    steps: list[dict]
    config: dict

    model_config = {"from_attributes": True}