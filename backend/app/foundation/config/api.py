"""系统配置 API 路由

提供配置的 RESTful API 接口。
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
from app.foundation.config.schema import (
    ConfigCreate,
    ConfigUpdate,
    ConfigResponse,
    ConfigListResponse,
    PublicConfigResponse,
    AnnouncementConfig,
    LogoConfig,
    AboutConfig,
    ContactConfig,
    RechargeConfig,
    RechargePermission,
    AllocationPermission,
    FeatureGlobalConfig,
    VisionProviderConfig,
    LLMProviderConfig,
    ModelConfigResponse,
)
from app.foundation.config.service import ConfigService

router = APIRouter(prefix="", tags=["系统配置"])


# ============ 公开接口（客户端用） ============


@router.get("/system/config", response_model=PublicConfigResponse)
async def get_public_configs(
    db: Session = Depends(get_db),
):
    """获取所有公开配置（供客户端使用）

    返回所有 is_public=True 的配置，按分组组织。
    """
    service = ConfigService(db)
    configs = service.get_public_configs(decrypt=True)
    return PublicConfigResponse(configs=configs)


@router.get("/system/config/{group}", response_model=dict[str, str])
async def get_group_configs(
    group: str,
    db: Session = Depends(get_db),
):
    """获取指定分组的配置

    Args:
        group: 分组键（如 system, ui, api）

    Returns:
        该分组下的所有配置键值对
    """
    service = ConfigService(db)
    return service.get_group(group, decrypt=True)


@router.get("/config/{group}/{key}")
async def get_config_value(
    group: str,
    key: str,
    db: Session = Depends(get_db),
):
    """获取单个配置值

    Args:
        group: 分组键
        key: 配置键

    Returns:
        配置值
    """
    service = ConfigService(db)
    value = service.get_config(group, key)
    if value is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="配置不存在")
    return {"config_value": value}


# ============ 管理员接口 ============


@router.get("/admin/config", response_model=ConfigListResponse)
async def list_all_configs(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有配置（管理员专用）

    Args:
        page: 页码
        page_size: 每页数量

    Returns:
        分页的配置列表
    """
    service = ConfigService(db)
    repo = service.repo

    skip = (page - 1) * page_size
    configs = repo.list_all(skip=skip, limit=page_size)
    total = repo.count()

    # 转换配置，处理加密值
    items = []
    for config in configs:
        value = config.config_value or ""
        if config.is_encrypted:
            value = service._decrypt(value)
        items.append(ConfigResponse(
            id=config.id,
            group_key=config.group_key,
            config_key=config.config_key,
            config_value=value,
            description=config.description,
            is_encrypted=config.is_encrypted,
            is_public=config.is_public,
            created_at=config.created_at,
            updated_at=config.updated_at,
        ))

    return ConfigListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("/admin/config", response_model=ConfigResponse)
async def create_config(
    config_data: ConfigCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """创建配置（管理员专用）

    Args:
        config_data: 配置创建数据

    Returns:
        创建的配置
    """
    service = ConfigService(db)

    # 加密处理
    value = config_data.config_value
    if config_data.is_encrypted and value:
        value = service._encrypt(value)

    config = service.repo.create(
        group_key=config_data.group_key,
        config_key=config_data.config_key,
        config_value=value,
        description=config_data.description,
        is_encrypted=config_data.is_encrypted,
        is_public=config_data.is_public,
    )

    # 发布配置变更事件
    service.emit_config_changed(
        group=config_data.group_key,
        key=config_data.config_key,
        old_value=None,
        new_value=config_data.config_value or "",
        operator_id=str(current_user.id),
    )

    return ConfigResponse(
        id=config.id,
        group_key=config.group_key,
        config_key=config.config_key,
        config_value=config_data.config_value or "",
        description=config.description,
        is_encrypted=config.is_encrypted,
        is_public=config.is_public,
        created_at=config.created_at,
        updated_at=config.updated_at,
    )


@router.put("/admin/config/{group}/{key}", response_model=ConfigResponse)
async def update_config(
    group: str,
    key: str,
    config_data: ConfigUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新配置（管理员专用）

    Args:
        group: 分组键
        key: 配置键
        config_data: 配置更新数据

    Returns:
        更新后的配置
    """
    service = ConfigService(db)

    # 获取现有配置
    existing = service.repo.get(group, key)
    if not existing:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="配置不存在")

    # 获取旧值（解密）
    old_value = existing.config_value or ""
    if existing.is_encrypted:
        old_value = service._decrypt(old_value)

    # 处理更新值
    update_value = config_data.config_value
    is_encrypted = config_data.is_encrypted if config_data.is_encrypted is not None else existing.is_encrypted

    if update_value is not None and is_encrypted:
        update_value = service._encrypt(update_value)

    # 更新配置
    config = service.repo.update(
        group_key=group,
        config_key=key,
        config_value=update_value,
        description=config_data.description,
        is_encrypted=config_data.is_encrypted,
        is_public=config_data.is_public,
    )

    # 发布配置变更事件
    service.emit_config_changed(
        group=group,
        key=key,
        old_value=old_value,
        new_value=config_data.config_value or "",
        operator_id=str(current_user.id),
    )

    # 返回解密后的值
    return_value = config.config_value or ""
    if config.is_encrypted:
        return_value = service._decrypt(return_value)

    return ConfigResponse(
        id=config.id,
        group_key=config.group_key,
        config_key=config.config_key,
        config_value=return_value,
        description=config.description,
        is_encrypted=config.is_encrypted,
        is_public=config.is_public,
        created_at=config.created_at,
        updated_at=config.updated_at,
    )


@router.delete("/admin/config/{group}/{key}")
async def delete_config(
    group: str,
    key: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """删除配置（管理员专用）

    Args:
        group: 分组键
        key: 配置键

    Returns:
        删除成功消息
    """
    service = ConfigService(db)
    service.delete_config(group, key, operator_id=str(current_user.id))
    return {"message": "配置已删除"}


@router.post("/admin/config/init")
async def initialize_configs(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """初始化默认配置（管理员专用）

    创建预置的默认配置项。
    """
    service = ConfigService(db)
    service.initialize_default_configs()
    return {"message": "默认配置已初始化"}

# ============ 公告类配置路由 ============

@router.get("/config/announcement", response_model=AnnouncementConfig)
async def get_announcement_config(
    db: Session = Depends(get_db),
):
    """获取公告配置（公开）"""
    service = ConfigService(db)
    value = service.get_config("announcement", "announcement_config")
    if not value:
        return AnnouncementConfig()
    return AnnouncementConfig.parse_raw(value)

@router.put("/config/announcement", response_model=ConfigResponse)
async def update_announcement_config(
    config_data: AnnouncementConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新公告配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="announcement",
        config_key="announcement_config",
        config_value=config_data.json(),
        description="公告配置",
        is_public=True,
    )
    service.emit_config_changed(
        group="announcement",
        key="announcement_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

@router.get("/config/about", response_model=AboutConfig)
async def get_about_config(
    db: Session = Depends(get_db),
):
    """获取关于信息配置（公开）"""
    service = ConfigService(db)
    value = service.get_config("system", "about_config")
    if not value:
        return AboutConfig()
    return AboutConfig.parse_raw(value)

@router.put("/config/about", response_model=ConfigResponse)
async def update_about_config(
    config_data: AboutConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新关于信息配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="system",
        config_key="about_config",
        config_value=config_data.json(),
        description="关于信息配置",
        is_public=True,
    )
    service.emit_config_changed(
        group="system",
        key="about_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

@router.get("/config/contact", response_model=ContactConfig)
async def get_contact_config(
    db: Session = Depends(get_db),
):
    """获取联系方式配置（公开）"""
    service = ConfigService(db)
    value = service.get_config("system", "contact_config")
    if not value:
        return ContactConfig()
    return ContactConfig.parse_raw(value)

@router.put("/config/contact", response_model=ConfigResponse)
async def update_contact_config(
    config_data: ContactConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新联系方式配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="system",
        config_key="contact_config",
        config_value=config_data.json(),
        description="联系方式配置",
        is_public=True,
    )
    service.emit_config_changed(
        group="system",
        key="contact_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

# ============ 财务类配置路由 ============

@router.get("/config/recharge", response_model=RechargeConfig)
async def get_recharge_config(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取充值配置（管理员专用）"""
    service = ConfigService(db)
    value = service.get_config("business", "recharge_config")
    if not value:
        return RechargeConfig()
    return RechargeConfig.parse_raw(value)

@router.put("/config/recharge", response_model=ConfigResponse)
async def update_recharge_config(
    config_data: RechargeConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新充值配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="business",
        config_key="recharge_config",
        config_value=config_data.json(),
        description="充值配置",
        is_public=False,
    )
    service.emit_config_changed(
        group="business",
        key="recharge_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

@router.get("/config/recharge/permission", response_model=RechargePermission)
async def get_recharge_permission(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取充值权限配置（管理员专用）"""
    service = ConfigService(db)
    value = service.get_config("business", "recharge_permission")
    if not value:
        return RechargePermission()
    return RechargePermission.parse_raw(value)

@router.put("/config/recharge/permission", response_model=ConfigResponse)
async def update_recharge_permission(
    config_data: RechargePermission,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新充值权限配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="business",
        config_key="recharge_permission",
        config_value=config_data.json(),
        description="充值权限配置",
        is_public=False,
    )
    service.emit_config_changed(
        group="business",
        key="recharge_permission",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

@router.get("/config/allocation/permission", response_model=AllocationPermission)
async def get_allocation_permission(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取划拨权限配置（管理员专用）"""
    service = ConfigService(db)
    value = service.get_config("business", "allocation_permission")
    if not value:
        return AllocationPermission()
    return AllocationPermission.parse_raw(value)

@router.put("/config/allocation/permission", response_model=ConfigResponse)
async def update_allocation_permission(
    config_data: AllocationPermission,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新划拨权限配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="business",
        config_key="allocation_permission",
        config_value=config_data.json(),
        description="划拨权限配置",
        is_public=False,
    )
    service.emit_config_changed(
        group="business",
        key="allocation_permission",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

# ============ 功能类配置路由 ============

@router.get("/config/feature/global", response_model=FeatureGlobalConfig)
async def get_feature_global_config(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取功能全局开关配置（管理员专用）"""
    service = ConfigService(db)
    value = service.get_config("feature_global", "feature_global_config")
    if not value:
        return FeatureGlobalConfig()
    return FeatureGlobalConfig.parse_raw(value)

@router.put("/config/feature/global", response_model=ConfigResponse)
async def update_feature_global_config(
    config_data: FeatureGlobalConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新功能全局开关配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.repo.create_or_update(
        group_key="feature_global",
        config_key="feature_global_config",
        config_value=config_data.json(),
        description="功能全局开关配置",
        is_public=False,
    )
    service.emit_config_changed(
        group="feature_global",
        key="feature_global_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return ConfigResponse.model_validate(config)

# ============ 模型配置路由 ============


@router.get("/config/models", response_model=ModelConfigResponse)
async def get_model_configs(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有模型配置（管理员专用）

    返回视觉模型和 LLM 模型的当前配置。
    """
    service = ConfigService(db)
    return service.get_model_configs()


@router.put("/config/models/vision", response_model=ConfigResponse)
async def update_vision_model_config(
    config_data: VisionProviderConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新视觉模型配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.update_vision_model_config(config_data)
    service.emit_config_changed(
        group="model",
        key="vision_provider_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return config


@router.put("/config/models/llm", response_model=ConfigResponse)
async def update_llm_model_config(
    config_data: LLMProviderConfig,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新 LLM 模型配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.update_llm_model_config(config_data)
    service.emit_config_changed(
        group="model",
        key="llm_provider_config",
        old_value=None,
        new_value=config_data.json(),
        operator_id=str(current_user.id),
    )
    return config
