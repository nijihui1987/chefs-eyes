"""User Service

This module provides business logic for user operations.
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    decode_refresh_token,
)
from app.foundation.user.model import User, UserRole
from app.foundation.user.repo import UserRepository
from app.foundation.user.schema import TokenResponse


class AuthService:
    """Authentication service"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    async def register(
        self,
        username: str,
        password: str,
        email: Optional[str] = None,
    ) -> User:
        """Register a new user"""
        password_hash = get_password_hash(password)
        user = self.repo.create(
            username=username,
            password_hash=password_hash,
            email=email,
            role=UserRole.USER.value,
        )
        return user

    async def login(self, username: str, password: str) -> TokenResponse:
        """Login user and return tokens"""
        user = self.repo.authenticate(username, password)
        if not user:
            raise AuthenticationError("用户名或密码错误")

        if not user.is_active:
            raise AuthenticationError("账号已被禁用")

        return self._create_token_response(user)

    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token"""
        payload = decode_refresh_token(refresh_token)
        if not payload:
            raise AuthenticationError("无效的 Refresh Token")

        user = self.repo.get_by_id(payload.user_id)
        if not user:
            raise AuthenticationError("用户不存在")

        if not user.is_active:
            raise AuthenticationError("账号已被禁用")

        return self._create_token_response(user)

    async def logout(self) -> dict:
        """Logout user"""
        return {"message": "登出成功"}

    def _create_token_response(self, user: User) -> TokenResponse:
        """Create token response for user"""
        token_data = {
            "sub": user.username,
            "user_id": user.id,
            "role": user.role,
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )


class UserService:
    """User management service"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    async def get_user(self, user_id: int) -> User:
        """Get user by ID"""
        return self.repo.get_by_id(user_id)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.repo.get_by_username(username)

    async def update_profile(self, user_id: int, **kwargs) -> User:
        """Update user profile"""
        return self.repo.update(user_id, **kwargs)

    async def change_password(self, user_id: int, new_password: str) -> User:
        """Change user password"""
        password_hash = get_password_hash(new_password)
        return self.repo.update(user_id, password_hash=password_hash)

    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
    ) -> list[User]:
        """List users with optional filtering"""
        return self.repo.list_users(skip=skip, limit=limit, role=role)

    async def delete_user(self, user_id: int) -> None:
        """Delete a user"""
        self.repo.delete(user_id)