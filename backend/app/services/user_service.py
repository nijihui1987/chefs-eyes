"""用户 Service"""
import random
import string
from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.core.exceptions import AuthorizationError, ValidationError
from app.repositories.user_repository import UserRepository
from app.repositories.balance_repository import BalanceRepository
from app.repositories.transaction_repository import TransactionRepository
from app.models.user import User, UserRole


def generate_anonymous_name() -> str:
    """生成随机匿名名称"""
    adjectives = ['快乐', '勇敢', '聪明', '可爱', '幸运', '阳光', '温柔', '自信', '热情', '真诚']
    nouns = ['用户', '食客', '厨师', '达人', '食神', '吃货', '美食家', '料理师', '厨师长', '美食达人']
    adj = random.choice(adjectives)
    noun = random.choice(nouns)
    number = random.randint(100, 999)
    return f"{adj}{noun}{number}"


class UserService:
    """用户服务"""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.balance_repo = BalanceRepository(db)
        self.transaction_repo = TransactionRepository(db)

    async def get_user(self, user_id: int) -> dict:
        """获取用户"""
        user = self.user_repo.get_by_id(user_id)
        return self._user_to_dict(user)

    async def get_user_profile(self, user_id: int) -> dict:
        """获取用户资料（包含更多字段）"""
        user = self.user_repo.get_by_id(user_id)
        return self._user_to_dict(user)

    async def create_user(
        self,
        username: str,
        email: Optional[str],
        password: str,
        role: str = "user",
        phone: Optional[str] = None,
        company_name: Optional[str] = None,
        parent_user_id: Optional[int] = None,
        creator: Optional[User] = None,
    ) -> dict:
        """创建用户（只有管理员可以创建用户）"""
        # 权限检查：只有 admin 能创建用户
        if creator and not creator.is_admin():
            raise AuthorizationError("需要管理员权限才能创建用户")

        password_hash = get_password_hash(password)
        # 生成匿名名称
        anonymous_name = generate_anonymous_name()
        user = self.user_repo.create(
            username=username,
            email=email,
            password_hash=password_hash,
            phone=phone,
            company_name=company_name,
            parent_user_id=parent_user_id,
            role=role,
            anonymous_name=anonymous_name,
        )

        return self._user_to_dict(user)

    async def update_user(
        self,
        user_id: int,
        updater: User,
        **kwargs
    ) -> dict:
        """更新用户（增强权限控制）"""
        user = self.user_repo.get_by_id(user_id)

        # 权限检查
        if not updater.can_manage_user(user_id, user.parent_user_id):
            raise AuthorizationError("无权更新此用户")

        # 普通用户不能修改自己的 role
        if updater.id == user_id and "role" in kwargs:
            del kwargs["role"]

        # 如果要禁用自己，不允许
        if updater.id == user_id and "is_active" in kwargs and not kwargs["is_active"]:
            raise ValidationError("不能禁用自己的账号")

        user = self.user_repo.update(user_id, **kwargs)
        return self._user_to_dict(user)

    async def update_profile(self, user_id: int, **kwargs) -> dict:
        """更新个人资料（当前用户修改自己）"""
        # 只允许更新特定字段
        allowed_fields = {'email', 'phone', 'company_name', 'notes', 'anonymous_name', 'nickname', 'real_name', 'position'}
        update_data = {k: v for k, v in kwargs.items() if k in allowed_fields}

        user = self.user_repo.update(user_id, **update_data)
        return self._user_to_dict(user)

    async def update_avatar(self, user_id: int, avatar_path: str) -> dict:
        """更新头像"""
        user = self.user_repo.update_avatar(user_id, avatar_path)
        return self._user_to_dict(user)

    async def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str,
        is_admin: bool = False
    ) -> dict:
        """修改密码"""
        user = self.user_repo.get_by_id(user_id)

        # 非管理员需要验证旧密码
        if not is_admin:
            if not verify_password(old_password, user.password_hash):
                raise ValidationError("旧密码不正确")

        user.password_hash = get_password_hash(new_password)
        self.db.flush()

        return {"message": "密码修改成功"}

    async def disable_user(self, user_id: int, is_active: bool, admin_user: User) -> dict:
        """禁用/启用用户"""
        if not admin_user.is_admin():
            raise AuthorizationError("需要管理员权限")

        if admin_user.id == user_id:
            raise ValidationError("不能禁用自己的账号")

        user = self.user_repo.update(user_id, is_active=is_active)
        return self._user_to_dict(user)

    async def delete_user(self, user_id: int, admin_user: User) -> None:
        """删除用户"""
        if not admin_user.is_admin():
            raise AuthorizationError("需要管理员权限")

        if admin_user.id == user_id:
            raise ValidationError("不能删除自己的账号")

        self.user_repo.delete(user_id)

    async def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        role: Optional[str] = None,
        keyword: Optional[str] = None,
        requester: Optional[User] = None
    ) -> dict:
        """获取用户列表（分页，只有管理员可访问）"""
        skip = (page - 1) * page_size

        users = self.user_repo.list(skip, page_size, role=role, keyword=keyword)
        total = self.user_repo.count(role=role, keyword=keyword)

        return {
            "users": [self._user_to_dict(u) for u in users],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def _user_to_dict(self, user: User) -> dict:
        """用户转字典（包含余额和消费信息）"""
        # 获取余额信息
        balance_record = self.balance_repo.get_or_create(user.id)
        balance = float(balance_record.balance)

        # 获取近7天消费和累计充值
        consumption_7d = self.transaction_repo.get_consumption_7d(user.id)
        total_recharge = self.transaction_repo.get_total_recharge(user.id)

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "phone": user.phone,
            "avatar": user.avatar,
            "company_name": user.company_name,
            "notes": user.notes,
            "parent_user_id": user.parent_user_id,
            "anonymous_name": user.anonymous_name,
            "nickname": user.nickname,
            "real_name": user.real_name,
            "position": user.position,
            "balance": balance,
            "consumption_7d": consumption_7d,
            "total_recharge": total_recharge,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
        }
