"""系统配置模型"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SystemConfig(Base):
    """系统配置表"""

    __tablename__ = "system_configs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_key: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    config_key: Mapped[str] = mapped_column(String(100), nullable=False)
    config_value: Mapped[str] = mapped_column(Text, nullable=True)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    is_encrypted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<SystemConfig {self.group_key}:{self.config_key}>"


# 配置分组常量
class ConfigGroup:
    """配置分组"""
    LLM = "llm"           # LLM 配置
    VISION = "vision"     # 视觉模型配置
    OSS = "oss"           # 对象存储配置
    VECTOR = "vector"     # 向量数据库配置
    SYSTEM = "system"      # 系统配置
    RATE_LIMIT = "rate_limit"  # 速率限制配置
    ANNOUNCEMENT = "announcement"  # 公告配置
    BUSINESS = "business"  # 业务/财务配置
    FEATURE_GLOBAL = "feature_global"  # 功能全局开关
