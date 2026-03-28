"""功能配置管理模块

提供插件级配置管理，支持配置的 CRUD 操作和插件启用/禁用集成。
"""
from app.infrastructure.feature.model import FeatureConfig
from app.infrastructure.feature.schema import (
    FeatureConfigCreate,
    FeatureConfigUpdate,
    FeatureConfigResponse,
    FeatureListResponse,
)
from app.infrastructure.feature.service import FeatureService
from app.infrastructure.feature.api import router as feature_router
from app.infrastructure.feature.manager import FeatureManager

__all__ = [
    "FeatureConfig",
    "FeatureConfigCreate",
    "FeatureConfigUpdate",
    "FeatureConfigResponse",
    "FeatureListResponse",
    "FeatureService",
    "feature_router",
    "FeatureManager",
]