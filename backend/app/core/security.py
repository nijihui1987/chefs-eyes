"""安全工具：JWT 和密码加密"""
from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException, Response, status, Cookie
from jose import JWTError, jwt
import bcrypt
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.models.user import User, UserRole


class TokenPayload(BaseModel):
    """Token 载荷"""
    sub: str  # username
    user_id: int
    role: str
    exp: datetime
    token_type: str = "access"


class RefreshTokenPayload(BaseModel):
    """Refresh Token 载荷"""
    sub: str  # username
    user_id: int
    role: str
    exp: datetime
    token_type: str = "refresh"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """哈希密码"""
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """创建 Access Token"""
    to_encode = data.copy()
    to_encode["token_type"] = "access"
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """创建 Refresh Token"""
    to_encode = data.copy()
    to_encode["token_type"] = "refresh"
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> TokenPayload | None:
    """解码 Access Token"""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        if payload.get("token_type") != "access":
            return None
        return TokenPayload(**payload)
    except JWTError:
        return None


def decode_refresh_token(token: str) -> RefreshTokenPayload | None:
    """解码 Refresh Token"""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        if payload.get("token_type") != "refresh":
            return None
        return RefreshTokenPayload(**payload)
    except JWTError:
        return None


def create_token_response(user: User) -> dict:
    """创建 Token 响应（包含 Access Token 和 Refresh Token）"""
    token_data = {"sub": user.username, "user_id": user.id, "role": user.role}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


def set_refresh_token_cookie(response: Response, refresh_token: str) -> None:
    """设置 Refresh Token Cookie"""
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        value=refresh_token,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
        samesite=settings.REFRESH_TOKEN_COOKIE_SAMESITE,
        httponly=True,
    )


def set_access_token_cookie(response: Response, access_token: str) -> None:
    """设置 Access Token Cookie（非 httpOnly，前端可读取）"""
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
        samesite=settings.REFRESH_TOKEN_COOKIE_SAMESITE,
        httponly=False,  # 前端需要读取
    )


def clear_access_token_cookie(response: Response) -> None:
    """清除 Access Token Cookie"""
    response.delete_cookie(
        key="access_token",
        secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
        samesite=settings.REFRESH_TOKEN_COOKIE_SAMESITE,
    )


def clear_refresh_token_cookie(response: Response) -> None:
    """清除 Refresh Token Cookie"""
    response.delete_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
        samesite=settings.REFRESH_TOKEN_COOKIE_SAMESITE,
        httponly=True,
    )


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> User:
    """获取当前用户（依赖注入）"""
    if not authorization or not authorization.startswith("Bearer "):
        raise AuthenticationError("缺少有效的认证令牌")

    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if not payload:
        raise AuthenticationError("无效的认证令牌")

    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise AuthenticationError("用户不存在")

    if not user.is_active:
        raise AuthenticationError("账号已被禁用")

    return user


def get_current_user_from_refresh_token(
    refresh_token: Annotated[str | None, Cookie()] = None,
    db: Session = Depends(get_db),
) -> User:
    """从 Refresh Token 获取当前用户（用于 /refresh 端点）"""
    if not refresh_token:
        raise AuthenticationError("缺少 Refresh Token")

    payload = decode_refresh_token(refresh_token)
    if not payload:
        raise AuthenticationError("无效的 Refresh Token")

    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise AuthenticationError("用户不存在")

    if not user.is_active:
        raise AuthenticationError("账号已被禁用")

    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """要求管理员权限"""
    if user.role != UserRole.ADMIN.value:
        raise AuthorizationError("需要管理员权限")
    return user


def require_role(allowed_roles: list[str]):
    """要求特定角色权限（装饰器工厂）"""
    def role_checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise AuthorizationError(f"需要以下权限之一: {', '.join(allowed_roles)}")
        return user
    return role_checker


def require_vip_or_admin(user: User = Depends(get_current_user)) -> User:
    """要求 VIP 或管理员权限"""
    if user.role not in [UserRole.VIP.value, UserRole.ADMIN.value]:
        raise AuthorizationError("需要 VIP 或管理员权限")
    return user
