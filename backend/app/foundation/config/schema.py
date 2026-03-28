"""系统配置 Pydantic Schema

提供配置数据的验证和序列化。
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ConfigBase(BaseModel):
    """配置基础Schema"""
    group_key: str = Field(..., description="配置分组键", max_length=50)
    config_key: str = Field(..., description="配置键", max_length=100)
    config_value: Optional[str] = Field(None, description="配置值")
    description: Optional[str] = Field(None, description="配置描述", max_length=255)
    is_encrypted: bool = Field(False, description="是否加密存储")
    is_public: bool = Field(False, description="是否公开（客户端可读）")


class ConfigCreate(ConfigBase):
    """创建配置请求"""
    pass


class ConfigUpdate(BaseModel):
    """更新配置请求"""
    config_value: Optional[str] = Field(None, description="配置值")
    description: Optional[str] = Field(None, description="配置描述", max_length=255)
    is_encrypted: Optional[bool] = Field(None, description="是否加密存储")
    is_public: Optional[bool] = Field(None, description="是否公开")


class ConfigResponse(ConfigBase):
    """配置响应（不返回加密值）"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConfigValueResponse(BaseModel):
    """配置值响应（仅返回值）"""
    config_value: str


class ConfigListResponse(BaseModel):
    """配置列表响应"""
    items: list[ConfigResponse]
    total: int
    page: int
    page_size: int


class ConfigGroupResponse(BaseModel):
    """配置分组响应"""
    group_key: str
    configs: dict[str, str]


class PublicConfigResponse(BaseModel):
    """公开配置响应（供客户端使用）"""
    configs: dict[str, dict[str, str]]
