"""Token 管理 API"""
from fastapi import APIRouter, Depends, Response

from app.core.security import (
    get_current_user,
    get_current_user_from_refresh_token,
    clear_refresh_token_cookie,
    clear_access_token_cookie,
)
from app.models.user import User
from app.schemas.auth import (
    TokenResponse,
    MessageResponse,
)
from app.services.auth_service import AuthService
from app.core.database import get_db
from sqlalchemy.orm import Session


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    response: Response,
    user: User = Depends(get_current_user_from_refresh_token),
    db: Session = Depends(get_db),
):
    """刷新 Token（使用 Refresh Token Cookie）"""
    service = AuthService(db)
    result = await service.refresh_token(user)

    # 重新设置 Refresh Token Cookie（滚动更新）
    set_refresh_token_cookie(response, result["refresh_token"])
    # 更新 Access Token Cookie
    set_access_token_cookie(response, result["access_token"])

    return result


@router.post("/logout", response_model=MessageResponse)
async def logout(
    response: Response,
    current_user: User = Depends(get_current_user),
):
    """用户登出"""
    # 清除 Refresh Token Cookie
    clear_refresh_token_cookie(response)
    # 清除 Access Token Cookie
    clear_access_token_cookie(response)
    return {"message": "登出成功"}