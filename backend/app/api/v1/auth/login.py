"""登录 API"""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    get_current_user,
    set_refresh_token_cookie,
    set_access_token_cookie,
)
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    PhoneLoginRequest,
)
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """用户登录"""
    service = AuthService(db)
    result = await service.login(request.username, request.password)

    # 设置 Refresh Token Cookie
    set_refresh_token_cookie(response, result["refresh_token"])
    # 设置 Access Token Cookie（前端可读取）
    set_access_token_cookie(response, result["access_token"])

    return result


@router.post("/login/phone", response_model=TokenResponse)
async def login_by_phone(
    request: PhoneLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """手机号登录（预留）"""
    service = AuthService(db)
    result = await service.login_by_phone(request.phone)

    set_refresh_token_cookie(response, result["refresh_token"])
    # 设置 Access Token Cookie（前端可读取）
    set_access_token_cookie(response, result["access_token"])

    return result