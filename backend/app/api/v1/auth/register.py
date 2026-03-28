"""注册 API"""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    set_refresh_token_cookie,
    set_access_token_cookie,
)
from app.schemas.auth import (
    RegisterRequest,
    TokenResponse,
    PhoneRegisterRequest,
)
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=TokenResponse)
async def register(
    request: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """用户注册"""
    service = AuthService(db)
    result = await service.register(
        username=request.username,
        password=request.password,
        phone=request.phone,
    )

    # 设置 Refresh Token Cookie
    set_refresh_token_cookie(response, result["refresh_token"])
    # 设置 Access Token Cookie（前端可读取）
    set_access_token_cookie(response, result["access_token"])

    return result


@router.post("/register/phone", response_model=TokenResponse)
async def register_by_phone(
    request: PhoneRegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """手机号注册（预留）"""
    service = AuthService(db)
    result = await service.register_by_phone(
        phone=request.phone,
        code=request.code,
    )

    set_refresh_token_cookie(response, result["refresh_token"])
    # 设置 Access Token Cookie（前端可读取）
    set_access_token_cookie(response, result["access_token"])

    return result