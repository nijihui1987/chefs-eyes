"""用户管理 API"""
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.core.exceptions import AuthorizationError
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserDisableRequest,
)
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("/", response_model=UserListResponse)
async def list_users(
    page: int = 1,
    page_size: int = 20,
    role: Optional[str] = None,
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取用户列表（管理员可访问，分页）"""
    service = UserService(db)
    return await service.list_users(
        page=page,
        page_size=page_size,
        role=role,
        keyword=keyword,
        requester=current_user,
    )


@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建用户（管理员）"""
    # 权限检查：需要管理员
    if not current_user.is_admin():
        raise AuthorizationError("需要管理员权限才能创建用户")

    service = UserService(db)
    return await service.create_user(
        username=user_data.username,
        email=user_data.email,
        password=user_data.password,
        role=user_data.role,
        phone=user_data.phone,
        company_name=user_data.company_name,
        parent_user_id=user_data.parent_user_id,
        creator=current_user,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取指定用户信息"""
    service = UserService(db)
    user = await service.get_user(user_id)

    # 权限检查：只有管理员可以查看任意用户
    if not current_user.is_admin():
        raise AuthorizationError("需要管理员权限")

    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新用户"""
    service = UserService(db)
    return await service.update_user(
        user_id=user_id,
        updater=current_user,
        **user_data.model_dump(exclude_unset=True),
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """删除用户（仅管理员）"""
    service = UserService(db)
    await service.delete_user(user_id, admin_user=current_user)
    return {"message": "用户已删除"}


@router.put("/{user_id}/disable", response_model=UserResponse)
async def disable_user(
    user_id: int,
    request: UserDisableRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """禁用/启用用户（仅管理员）"""
    service = UserService(db)
    return await service.disable_user(
        user_id=user_id,
        is_active=request.is_active,
        admin_user=current_user,
    )