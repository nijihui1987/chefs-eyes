"""配置 Schema"""
from datetime import datetime

from pydantic import BaseModel


class ConfigBase(BaseModel):
    """配置基础"""
    group_key: str
    config_key: str
    config_value: str | None = None
    description: str | None = None
    is_encrypted: bool = False


class ConfigCreate(ConfigBase):
    """创建配置"""
    pass


class ConfigUpdate(BaseModel):
    """更新配置"""
    config_value: str | None = None
    description: str | None = None
    is_encrypted: bool | None = None


class ConfigResponse(ConfigBase):
    """配置响应"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConfigGroupResponse(BaseModel):
    """配置分组响应"""
    group_key: str
    configs: list[ConfigResponse]


class ConfigValueUpdate(BaseModel):
    """配置值更新"""
    config_value: str


class ConfigValueResponse(BaseModel):
    """配置值响应"""
    config_value: str
