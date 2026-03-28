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


# ============================================================
# 系统配置 Schema
# ============================================================


class AnnouncementConfig(BaseModel):
    """公告配置"""
    enabled: bool = Field(False, description="是否启用公告")
    content: str = Field("", description="公告内容")
    type: str = Field("banner", description="公告类型: banner | popup | inline")
    platforms: list[str] = Field(["pc", "mobile"], description="显示平台")


class LogoConfig(BaseModel):
    """Logo 配置"""
    pc_logo: str = Field("", description="PC端Logo URL")
    mobile_logo: str = Field("", description="移动端Logo URL")
    login_logo: str = Field("", description="登录页Logo URL")
    favicon: str = Field("", description="网站图标URL")
    logo_text: str = Field("", description="Logo文字")


class AboutConfig(BaseModel):
    """关于信息"""
    version: str = Field("1.0.0", description="版本号")
    company_name: str = Field("", description="公司名称")
    description: str = Field("", description="描述")
    website: str = Field("", description="官网地址")


class ContactConfig(BaseModel):
    """联系方式"""
    email: str = Field("", description="邮箱")
    phone: str = Field("", description="联系电话")
    wechat: str = Field("", description="微信号")
    address: str = Field("", description="地址")
    business_hours: str = Field("", description="营业时间")


class RechargeConfig(BaseModel):
    """充值配置"""
    enabled: bool = Field(True, description="是否启用充值")
    min_amount: float = Field(1.0, description="单次最小充值金额")
    max_amount: float = Field(10000.0, description="单次最大充值金额")
    coin_exchange_rate: float = Field(10.0, description="金币兑换比例")
    bulk_discount_enabled: bool = Field(True, description="是否启用批量折扣")
    bulk_discount_threshold: float = Field(100.0, description="批量折扣门槛金额")
    bulk_discount_rate: float = Field(10.0, description="批量折扣比例(%)")


class RechargePermission(BaseModel):
    """充值权限"""
    allow_user: bool = Field(True, description="是否允许普通用户充值")


class AllocationPermission(BaseModel):
    """划拨权限"""
    enabled: bool = Field(True, description="是否启用划拨功能")
    allowed_roles: list[str] = Field(["admin"], description="允许划拨的角色列表")


class FeatureGlobalConfig(BaseModel):
    """功能全局开关"""
    plugin_enabled: bool = Field(True, description="插件功能开关")
    masterpiece_enabled: bool = Field(True, description="杰作功能开关")
    batch_enabled: bool = Field(True, description="批量功能开关")
    enhance_enabled: bool = Field(True, description="增强功能开关")


# ============================================================
# 模型配置 Schema
# ============================================================


class VisionProviderConfig(BaseModel):
    """视觉模型提供商配置"""
    provider: str = Field(..., description="提供商名称 (openai, anthropic, zhipu)")
    api_key: str = Field("", description="API Key")
    api_base: Optional[str] = Field(None, description="API Base URL")
    model: str = Field(..., description="模型名称")
    enabled: bool = Field(True, description="是否启用")


class LLMProviderConfig(BaseModel):
    """LLM 模型提供商配置"""
    provider: str = Field(..., description="提供商名称 (openai, anthropic, zhipu)")
    api_key: str = Field("", description="API Key")
    api_base: Optional[str] = Field(None, description="API Base URL")
    model: str = Field(..., description="模型名称")
    model_id: str = Field(..., description="模型ID")
    enabled: bool = Field(True, description="是否启用")


class ModelConfigResponse(BaseModel):
    """模型配置响应"""
    vision: VisionProviderConfig
    llm: LLMProviderConfig
