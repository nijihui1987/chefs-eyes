"""User Dependencies

This module provides FastAPI dependency injection for user authentication and authorization.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database.session import get_db
from app.core.security import decode_access_token
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.foundation.user.model import User, UserRole
from app.foundation.user.repo import UserRepository


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> User:
    """Get current authenticated user from JWT token.

    Usage:
        @app.get("/protected")
        def protected_route(user: User = Depends(get_current_user)):
            ...
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise AuthenticationError("缺少有效的认证令牌")

    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if not payload:
        raise AuthenticationError("无效的认证令牌")

    repo = UserRepository(db)
    user = repo.get_by_id(payload.user_id)
    if not user:
        raise AuthenticationError("用户不存在")

    if not user.is_active:
        raise AuthenticationError("账号已被禁用")

    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Require admin role.

    Usage:
        @app.get("/admin-only")
        def admin_route(user: User = Depends(require_admin)):
            ...
    """
    if user.role != UserRole.ADMIN.value:
        raise AuthorizationError("需要管理员权限")
    return user


def require_vip(user: User = Depends(get_current_user)) -> User:
    """Require VIP or admin role.

    Usage:
        @app.get("/vip-only")
        def vip_route(user: User = Depends(require_vip)):
            ...
    """
    if user.role not in [UserRole.VIP.value, UserRole.ADMIN.value]:
        raise AuthorizationError("需要 VIP 或管理员权限")
    return user


def require_role(allowed_roles: list[str]):
    """Factory for requiring specific roles.

    Usage:
        @app.get("/manager-only")
        def manager_route(user: User = Depends(require_role(["manager", "admin"]))):
            ...
    """
    def role_checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise AuthorizationError(
                f"需要以下权限之一: {', '.join(allowed_roles)}"
            )
        return user
    return role_checker


# Type aliases for convenience
CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(require_admin)]
VipUser = Annotated[User, Depends(require_vip)]