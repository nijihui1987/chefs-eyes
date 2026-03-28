"""功能配置 API 路由

提供功能配置的 RESTful API 接口。
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
from app.infrastructure.feature.schema import (
    FeatureConfigCreate,
    FeatureConfigUpdate,
    FeatureConfigResponse,
    FeatureListResponse,
    FeaturePluginResponse,
    FeaturePluginListResponse,
)
from app.infrastructure.feature.service import FeatureService

router = APIRouter(prefix="/features", tags=["功能配置"])


# ============ 插件配置接口 ============


@router.get("/{plugin_id}/config", response_model=FeaturePluginResponse)
async def get_plugin_config(
    plugin_id: str,
    db: Session = Depends(get_db),
):
    """获取插件的所有配置

    Args:
        plugin_id: 插件标识

    Returns:
        该插件的所有配置
    """
    service = FeatureService(db)
    configs = service.get_plugin_configs(plugin_id)
    return FeaturePluginResponse(plugin_id=plugin_id, configs=configs)


@router.get("/{plugin_id}/config/{key}")
async def get_config_value(
    plugin_id: str,
    key: str,
    default: Optional[str] = Query(None, description="默认值"),
    db: Session = Depends(get_db),
):
    """获取单个配置值

    Args:
        plugin_id: 插件标识
        key: 配置键
        default: 默认值

    Returns:
        配置值
    """
    service = FeatureService(db)
    value = service.get_config(plugin_id, key, default=default)
    return {"plugin_id": plugin_id, "key": key, "value": value}


@router.post("/{plugin_id}/config", response_model=FeatureConfigResponse)
async def create_config(
    plugin_id: str,
    config_data: FeatureConfigCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """创建配置（管理员专用）

    Args:
        plugin_id: 插件标识
        config_data: 配置创建数据

    Returns:
        创建的配置
    """
    service = FeatureService(db)

    # 确保 plugin_id 一致
    config_data.plugin_id = plugin_id

    config = service.repo.create(
        plugin_id=config_data.plugin_id,
        config_key=config_data.config_key,
        config_value=config_data.config_value,
        description=config_data.description,
    )

    return FeatureConfigResponse(
        id=config.id,
        plugin_id=config.plugin_id,
        config_key=config.config_key,
        config_value=config.config_value,
        description=config.description,
        created_at=config.created_at,
        updated_at=config.updated_at,
    )


@router.put("/{plugin_id}/config/{key}", response_model=FeatureConfigResponse)
async def update_config(
    plugin_id: str,
    key: str,
    config_data: FeatureConfigUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新配置（管理员专用）

    Args:
        plugin_id: 插件标识
        key: 配置键
        config_data: 配置更新数据

    Returns:
        更新后的配置
    """
    service = FeatureService(db)

    # 使用 upsert 行为
    config = service.set_config(
        plugin_id=plugin_id,
        key=key,
        value=config_data.config_value or "",
        description=config_data.description,
    )

    # 获取完整配置
    full_config = service.repo.get(plugin_id, key)
    return FeatureConfigResponse(
        id=full_config.id,
        plugin_id=full_config.plugin_id,
        config_key=full_config.config_key,
        config_value=full_config.config_value,
        description=full_config.description,
        created_at=full_config.created_at,
        updated_at=full_config.updated_at,
    )


@router.delete("/{plugin_id}/config/{key}")
async def delete_config(
    plugin_id: str,
    key: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """删除配置（管理员专用）

    Args:
        plugin_id: 插件标识
        key: 配置键

    Returns:
        删除成功消息
    """
    service = FeatureService(db)
    service.delete_config(plugin_id, key)
    return {"message": "配置已删除"}


# ============ 管理员接口 ============


@router.get("/admin/features", response_model=FeaturePluginListResponse)
async def list_all_features(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有插件配置（管理员专用）

    返回所有插件及其配置。
    """
    service = FeatureService(db)
    plugin_ids = service.get_all_plugin_ids()

    plugins = []
    for plugin_id in plugin_ids:
        configs = service.get_plugin_configs(plugin_id)
        plugins.append(FeaturePluginResponse(plugin_id=plugin_id, configs=configs))

    return FeaturePluginListResponse(plugins=plugins)


@router.get("/admin/configs", response_model=FeatureListResponse)
async def list_all_configs(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有配置（分页，管理员专用）

    Args:
        page: 页码
        page_size: 每页数量

    Returns:
        分页的配置列表
    """
    service = FeatureService(db)
    skip = (page - 1) * page_size
    items, total = service.list_all_configs(skip=skip, limit=page_size)

    return FeatureListResponse(
        items=[FeatureConfigResponse(**item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/{plugin_id}/config/init")
async def init_plugin_configs(
    plugin_id: str,
    configs: dict[str, str],
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """初始化插件默认配置（管理员专用）

    Args:
        plugin_id: 插件标识
        configs: 配置字典，格式为 {key: value}

    Returns:
        初始化成功消息
    """
    service = FeatureService(db)

    # 转换为 (value, description) 格式
    configs_dict = {key: (value, None) for key, value in configs.items()}
    service.init_plugin_configs(plugin_id, configs_dict)

    return {"message": f"插件 {plugin_id} 默认配置已初始化"}