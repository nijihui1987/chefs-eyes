"""用户 Repository"""
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.user import User


class UserRepository:
    """用户数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User:
        """根据 ID 获取用户"""
        result = self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundError(f"用户 ID {user_id} 不存在")
        return user

    def get_by_ids(self, user_ids: list[int]) -> list[User]:
        """批量获取用户（用于避免 N+1 查询）"""
        if not user_ids:
            return []
        result = self.db.execute(select(User).where(User.id.in_(user_ids)))
        return list(result.scalars().all())

    def get_by_username(self, username: str) -> User | None:
        """根据用户名获取用户"""
        result = self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    def get_by_email(self, email: str) -> User | None:
        """根据邮箱获取用户"""
        result = self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    def get_by_phone(self, phone: str) -> User | None:
        """根据手机号获取用户"""
        result = self.db.execute(select(User).where(User.phone == phone))
        return result.scalar_one_or_none()

    def get_children(
        self,
        parent_user_id: int,
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> list[User]:
        """获取下级用户列表"""
        from sqlalchemy import or_
        query = select(User).where(User.parent_user_id == parent_user_id)

        if role:
            query = query.where(User.role == role)
        if keyword:
            query = query.where(
                or_(
                    User.username.like(f"%{keyword}%"),
                    User.phone.like(f"%{keyword}%"),
                    User.anonymous_name.like(f"%{keyword}%"),
                )
            )

        query = query.offset(skip).limit(limit)
        result = self.db.execute(query)
        return list(result.scalars().all())

    def count_children(
        self,
        parent_user_id: int,
        role: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> int:
        """统计下级用户数量"""
        from sqlalchemy import func, or_

        query = select(func.count(User.id)).where(User.parent_user_id == parent_user_id)

        if role:
            query = query.where(User.role == role)
        if keyword:
            query = query.where(
                or_(
                    User.username.like(f"%{keyword}%"),
                    User.phone.like(f"%{keyword}%"),
                    User.anonymous_name.like(f"%{keyword}%"),
                )
            )

        result = self.db.execute(query)
        return result.scalar_one()

    def create(
        self,
        username: str,
        email: Optional[str] = None,
        password_hash: str = None,
        phone: Optional[str] = None,
        company_name: Optional[str] = None,
        parent_user_id: Optional[int] = None,
        **kwargs
    ) -> User:
        """创建用户"""
        # 检查用户名是否已存在
        existing = self.get_by_username(username)
        if existing:
            raise ConflictError(f"用户名 {username} 已存在")

        # 检查邮箱唯一性（如果提供）
        if email:
            existing = self.get_by_email(email)
            if existing:
                raise ConflictError(f"邮箱 {email} 已存在")

        # 检查手机号唯一性（如果提供）
        if phone:
            existing = self.get_by_phone(phone)
            if existing:
                raise ConflictError(f"手机号 {phone} 已存在")

        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            phone=phone,
            company_name=company_name,
            parent_user_id=parent_user_id,
            **kwargs
        )
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user

    def update(self, user_id: int, **kwargs) -> User:
        """更新用户"""
        user = self.get_by_id(user_id)

        # 检查邮箱唯一性
        if "email" in kwargs and kwargs["email"] != user.email:
            if kwargs["email"]:
                existing = self.get_by_email(kwargs["email"])
                if existing:
                    raise ConflictError(f"邮箱 {kwargs['email']} 已存在")

        # 检查手机号唯一性
        if "phone" in kwargs and kwargs["phone"] != user.phone:
            if kwargs["phone"]:
                existing = self.get_by_phone(kwargs["phone"])
                if existing:
                    raise ConflictError(f"手机号 {kwargs['phone']} 已存在")

        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)

        self.db.flush()
        self.db.refresh(user)
        return user

    def update_avatar(self, user_id: int, avatar_path: str) -> User:
        """更新用户头像"""
        user = self.get_by_id(user_id)
        user.avatar = avatar_path
        self.db.flush()
        self.db.refresh(user)
        return user

    def delete(self, user_id: int) -> None:
        """删除用户"""
        user = self.get_by_id(user_id)
        self.db.delete(user)
        self.db.flush()

    def list(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
        vip_id: Optional[int] = None,
        keyword: Optional[str] = None,
    ) -> list[User]:
        """获取用户列表（支持过滤）"""
        from sqlalchemy import or_
        query = select(User)

        if role:
            query = query.where(User.role == role)
        if vip_id is not None:
            query = query.where(User.parent_user_id == vip_id)
        if keyword:
            # 增强搜索：同时搜索 username, phone, anonymous_name
            query = query.where(
                or_(
                    User.username.like(f"%{keyword}%"),
                    User.phone.like(f"%{keyword}%"),
                    User.anonymous_name.like(f"%{keyword}%"),
                )
            )

        query = query.offset(skip).limit(limit)
        result = self.db.execute(query)
        return list(result.scalars().all())

    def count(
        self,
        role: Optional[str] = None,
        vip_id: Optional[int] = None,
        keyword: Optional[str] = None,
    ) -> int:
        """统计用户数量（支持过滤）"""
        from sqlalchemy import func, or_
        query = select(func.count(User.id))

        if role:
            query = query.where(User.role == role)
        if vip_id is not None:
            query = query.where(User.parent_user_id == vip_id)
        if keyword:
            query = query.where(
                or_(
                    User.username.like(f"%{keyword}%"),
                    User.phone.like(f"%{keyword}%"),
                    User.anonymous_name.like(f"%{keyword}%"),
                )
            )

        result = self.db.execute(query)
        return result.scalar_one()
