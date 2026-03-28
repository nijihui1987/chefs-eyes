"""配置管理 API"""
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
from app.schemas.config import ConfigCreate, ConfigUpdate, ConfigResponse, ConfigGroupResponse, ConfigValueUpdate, ConfigValueResponse
from app.services.config_service import ConfigService


router = APIRouter(prefix="/config", tags=["配置管理"])


# ============ 具体路由必须放在通用路由之前 ============


# ---------- 管理员专用 ----------


@router.get("/groups", response_model=list[str])
async def list_groups(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有配置分组"""
    service = ConfigService(db)
    return service.get_all_groups()


@router.post("/", response_model=ConfigResponse)
async def create_config(
    config_data: ConfigCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """创建配置（需管理员权限）"""
    service = ConfigService(db)
    return service.create_config(
        group_key=config_data.group_key,
        config_key=config_data.config_key,
        config_value=config_data.config_value,
        description=config_data.description,
        is_encrypted=config_data.is_encrypted,
    )


# ---------- 速率限制配置 ----------


@router.get(
    "/rate_limit",
    summary="获取速率限制配置",
    description="获取当前速率限制配置（管理员专用）",
)
async def get_rate_limit_config(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取速率限制配置"""
    from app.models.config import ConfigGroup
    from app.services.rate_limiter_service import rate_limiter

    return rate_limiter.get_config_value(db)


class RateLimitConfigUpdate(BaseModel):
    """速率限制配置更新"""
    window_seconds: Optional[int] = Field(None, ge=60, le=3600, description="时间窗口（秒），60-3600")
    max_attempts: Optional[int] = Field(None, ge=1, le=10, description="最大尝试次数，1-10")
    block_seconds: Optional[int] = Field(None, ge=60, le=7200, description="阻止时间（秒），60-7200")


@router.put(
    "/rate_limit",
    summary="更新速率限制配置",
    description="更新速率限制配置（管理员专用）",
)
async def update_rate_limit_config(
    config_data: RateLimitConfigUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新速率限制配置"""
    from app.models.config import ConfigGroup
    from app.services.rate_limiter_service import rate_limiter

    service = ConfigService(db)

    if config_data.window_seconds is not None:
        existing = service.get_config(ConfigGroup.RATE_LIMIT, "window_seconds")
        if existing:
            service.update_config(existing["id"], config_value=str(config_data.window_seconds))
        else:
            service.create_config(
                group_key=ConfigGroup.RATE_LIMIT,
                config_key="window_seconds",
                config_value=str(config_data.window_seconds),
                description="速率限制时间窗口（秒）",
            )

    if config_data.max_attempts is not None:
        existing = service.get_config(ConfigGroup.RATE_LIMIT, "max_attempts")
        if existing:
            service.update_config(existing["id"], config_value=str(config_data.max_attempts))
        else:
            service.create_config(
                group_key=ConfigGroup.RATE_LIMIT,
                config_key="max_attempts",
                config_value=str(config_data.max_attempts),
                description="速率限制最大尝试次数",
            )

    if config_data.block_seconds is not None:
        existing = service.get_config(ConfigGroup.RATE_LIMIT, "block_seconds")
        if existing:
            service.update_config(existing["id"], config_value=str(config_data.block_seconds))
        else:
            service.create_config(
                group_key=ConfigGroup.RATE_LIMIT,
                config_key="block_seconds",
                config_value=str(config_data.block_seconds),
                description="速率限制阻止时间（秒）",
            )

    rate_limiter.invalidate_cache()
    return rate_limiter.get_config_value(db)


@router.put("/{config_id}", response_model=ConfigResponse)
async def update_config(
    config_id: int,
    config_data: ConfigUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新配置（需管理员权限）"""
    service = ConfigService(db)
    update_data = config_data.model_dump(exclude_unset=True)
    return service.update_config(config_id, **update_data)


# ---------- 公开的快捷路由（PUT必须在通用路由之前）----------


@router.get("/system/announcement")
async def get_announcement(
    db: Session = Depends(get_db),
):
    """获取顶通公告配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("system", "announcement")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/system/announcement", response_model=ConfigResponse)
async def save_announcement(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存顶通公告配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("system", "announcement")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="system",
            config_key="announcement",
            config_value=data.config_value,
            description="顶通公告配置",
        )


@router.get("/system/tutorial")
async def get_tutorial(
    db: Session = Depends(get_db),
):
    """获取使用教程配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("system", "tutorial")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/system/tutorial", response_model=ConfigResponse)
async def save_tutorial(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存使用教程配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("system", "tutorial")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="system",
            config_key="tutorial",
            config_value=data.config_value,
            description="使用教程配置",
        )


@router.get("/system/logo")
async def get_logo(
    db: Session = Depends(get_db),
):
    """获取Logo配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("system", "logo")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/system/logo", response_model=ConfigResponse)
async def save_logo(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存Logo配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("system", "logo")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="system",
            config_key="logo",
            config_value=data.config_value,
            description="Logo配置",
        )


@router.get("/home/features")
async def get_features(
    db: Session = Depends(get_db),
):
    """获取首页功能配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("home", "features")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/home/features", response_model=ConfigResponse)
async def save_features(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存首页功能配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("home", "features")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="home",
            config_key="features",
            config_value=data.config_value,
            description="首页功能配置",
        )


# ---------- 联系作者 ----------

@router.get("/system/contact-author")
async def get_contact_author(
    db: Session = Depends(get_db),
):
    """获取联系作者配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("system", "contact_author")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/system/contact-author", response_model=ConfigResponse)
async def save_contact_author(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存联系作者配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("system", "contact_author")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="system",
            config_key="contact_author",
            config_value=data.config_value,
            description="联系作者配置（Markdown格式）",
        )


# ---------- 移动端浮窗广告 ----------

@router.get("/mobile/floating-ad")
async def get_mobile_floating_ad(
    db: Session = Depends(get_db),
):
    """获取移动端浮窗广告配置（公开）"""
    service = ConfigService(db)
    config = service.get_config("mobile", "floating_ad")
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/mobile/floating-ad", response_model=ConfigResponse)
async def save_mobile_floating_ad(
    data: ConfigValueUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存移动端浮窗广告配置（需管理员权限）"""
    service = ConfigService(db)
    existing = service.get_config("mobile", "floating_ad")
    if existing:
        return service.update_config(existing["id"], config_value=data.config_value)
    else:
        return service.create_config(
            group_key="mobile",
            config_key="floating_ad",
            config_value=data.config_value,
            description="移动端浮窗广告图片URL",
        )


# ---------- 通用路由（放在最后） ----------

@router.delete("/{config_id}")
async def delete_config(
    config_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """删除配置（需管理员权限）"""
    service = ConfigService(db)
    service.delete_config(config_id)
    return {"message": "配置已删除"}


@router.get("/", response_model=list[ConfigResponse])
async def list_configs(
    skip: int = 0,
    limit: int = 100,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有配置列表（需管理员权限）"""
    service = ConfigService(db)
    return service.list_configs(skip=skip, limit=limit)


@router.get("/{group_key}", response_model=ConfigGroupResponse)
async def get_group_configs(
    group_key: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取指定分组的所有配置"""
    service = ConfigService(db)
    configs = service.get_group_configs(group_key)
    return ConfigGroupResponse(group_key=group_key, configs=configs)


@router.get("/{group_key}/{config_key}")
async def get_config(
    group_key: str,
    config_key: str,
    db: Session = Depends(get_db),
):
    """获取单个配置（公开）"""
    service = ConfigService(db)
    config = service.get_config(group_key, config_key)
    if not config:
        return ConfigValueResponse(config_value="")
    return ConfigValueResponse(config_value=config.get("config_value", ""))


@router.put("/{group_key}/{config_key}", response_model=ConfigResponse)
async def update_config_by_key(
    group_key: str,
    config_key: str,
    config_data: ConfigUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """通过 group_key 和 config_key 更新配置（需管理员权限）"""
    service = ConfigService(db)
    config = service.get_config(group_key, config_key)
    if not config:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="配置不存在")
    update_data = config_data.model_dump(exclude_unset=True)
    return service.update_config(config["id"], **update_data)