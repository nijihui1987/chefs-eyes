"""用户资料 API"""
import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user
from app.core.exceptions import ValidationError
from app.models.user import User
from app.schemas.user import (
    UserResponse,
    PasswordChange,
    UserProfileUpdate,
)
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """获取当前用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前用户资料"""
    service = UserService(db)
    return await service.update_profile(
        user_id=current_user.id,
        **profile_data.model_dump(exclude_unset=True),
    )


@router.post("/me/avatar", response_model=UserResponse)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """上传头像"""
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise ValidationError("只支持 JPG、PNG、GIF、WebP 格式的图片")

    # 验证文件大小 (最大 2MB)
    contents = await file.read()
    if len(contents) > 2 * 1024 * 1024:
        raise ValidationError("图片大小不能超过 2MB")

    # 生成唯一文件名
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"avatar_{current_user.id}_{uuid.uuid4().hex}.{ext}"

    # 确保目录存在
    avatar_dir = os.path.join(settings.STATIC_DIR, "images", "avatars")
    os.makedirs(avatar_dir, exist_ok=True)

    # 保存文件
    file_path = os.path.join(avatar_dir, filename)
    with open(file_path, "wb") as f:
        f.write(contents)

    # 更新数据库
    avatar_url = f"/static/images/avatars/{filename}"
    service = UserService(db)
    return await service.update_avatar(current_user.id, avatar_url)


@router.put("/me/password")
async def change_own_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前用户密码"""
    service = UserService(db)
    return await service.change_password(
        user_id=current_user.id,
        old_password=password_data.old_password,
        new_password=password_data.new_password,
    )