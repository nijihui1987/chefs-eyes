"""用户模型"""
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserRole(str, Enum):
    """用户角色枚举"""
    ADMIN = "admin"
    USER = "user"


class User(Base):
    """用户表"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=UserRole.USER.value)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # 新增字段
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True, nullable=True, index=True)
    avatar: Mapped[str] = mapped_column(String(500), nullable=False,
                                        default="/static/images/default_avatar.png")
    company_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parent_user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True
    )
    # 匿名名称（用户注册时自动生成，用户可自行修改）
    anonymous_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    # 个人信息扩展字段
    nickname: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    real_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # 关系
    parent: Mapped[Optional["User"]] = relationship(
        "User", remote_side=[id], back_populates="children"
    )
    children: Mapped[list["User"]] = relationship("User", back_populates="parent")

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<User {self.username}>"

    def is_admin(self) -> bool:
        """检查是否为管理员"""
        return self.role == UserRole.ADMIN.value

    def can_manage_user(self, target_user_id: int, target_parent_user_id: Optional[int]) -> bool:
        """检查是否能管理目标用户"""
        if self.is_admin():
            return True
        return False
