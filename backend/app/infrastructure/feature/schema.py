"""功能配置 Pydantic Schema

提供功能配置数据的验证和序列化。
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FeatureConfigBase(BaseModel):
    """功能配置基础 Schema"""
    plugin_id: str = Field(..., description="插件标识", max_length=50)
    config_key: str = Field(..., description="配置键", max_length=100)
    config_value: Optional[str] = Field(None, description="配置值")
    description: Optional[str] = Field(None, description="配置描述", max_length=255)


class FeatureConfigCreate(FeatureConfigBase):
    """创建功能配置请求"""
    pass


class FeatureConfigUpdate(BaseModel):
    """更新功能配置请求"""
    config_value: Optional[str] = Field(None, description="配置值")
    description: Optional[str] = Field(None, description="配置描述", max_length=255)


class FeatureConfigResponse(FeatureConfigBase):
    """功能配置响应"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FeaturePluginResponse(BaseModel):
    """插件配置响应（返回该插件所有配置）"""
    plugin_id: str
    configs: dict[str, str]


class FeatureListResponse(BaseModel):
    """功能配置列表响应"""
    items: list[FeatureConfigResponse]
    total: int
    page: int
    page_size: int


class FeaturePluginListResponse(BaseModel):
    """所有插件配置响应"""
    plugins: list[FeaturePluginResponse]