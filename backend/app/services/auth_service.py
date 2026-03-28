"""认证 Service"""
import random

from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    get_password_hash,
)
from app.repositories.user_repository import UserRepository
from app.models.user import User, UserRole


class AuthService:
    """认证服务"""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    async def login(self, username: str, password: str) -> dict:
        """登录"""
        user = self.user_repo.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            raise AuthenticationError("用户名或密码错误")

        if not user.is_active:
            raise AuthenticationError("账号已被禁用")

        return self._create_tokens(user)

    async def login_by_phone(self, phone: str) -> dict:
        """手机号登录（预留，暂不验证验证码）"""
        user = self.user_repo.get_by_phone(phone)
        if not user:
            raise AuthenticationError("该手机号未注册")

        if not user.is_active:
            raise AuthenticationError("账号已被禁用")

        return self._create_tokens(user)

    async def register(
        self,
        username: str,
        password: str,
        phone: str | None = None,
    ) -> dict:
        """注册"""
        # 检查用户名
        existing = self.user_repo.get_by_username(username)
        if existing:
            raise ConflictError(f"用户名 {username} 已存在")

        # 检查手机号（如果提供）
        if phone:
            existing = self.user_repo.get_by_phone(phone)
            if existing:
                raise ConflictError(f"手机号 {phone} 已注册")

        # 创建用户
        password_hash = get_password_hash(password)
        user = self.user_repo.create(
            username=username,
            password_hash=password_hash,
            phone=phone,
            role=UserRole.USER.value,
        )

        return self._create_tokens(user)

    async def register_by_phone(self, phone: str, code: str) -> dict:
        """手机号注册（预留，暂不验证验证码）"""
        # 检查手机号
        existing = self.user_repo.get_by_phone(phone)
        if existing:
            raise ConflictError(f"手机号 {phone} 已注册")

        # 生成用户名（手机号作为基础）
        username = f"user_{phone[-4:]}{random.randint(1000, 9999)}"

        # 创建用户
        password_hash = get_password_hash(code)  # 验证码作为临时密码
        user = self.user_repo.create(
            username=username,
            password_hash=password_hash,
            phone=phone,
            role=UserRole.USER.value,
        )

        return self._create_tokens(user)

    async def refresh_token(self, user: User) -> dict:
        """刷新 Token"""
        return self._create_tokens(user)

    async def logout(self) -> dict:
        """登出"""
        return {"message": "登出成功"}

    def _create_tokens(self, user: User) -> dict:
        """创建 Token 响应"""
        token_data = {
            "sub": user.username,
            "user_id": user.id,
            "role": user.role
        }
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
