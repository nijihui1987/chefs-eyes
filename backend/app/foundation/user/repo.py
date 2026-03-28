"""User Repository

This module provides data access layer for user operations.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.foundation.user.model import User
from app.core.security import verify_password


class UserRepository:
    """User data access layer"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User:
        """Get user by ID"""
        result = self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundError(f"用户 ID {user_id} 不存在")
        return user

    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        result = self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        result = self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    def create(
        self,
        username: str,
        password_hash: str,
        email: Optional[str] = None,
        role: str = "user",
    ) -> User:
        """Create a new user"""
        # Check username uniqueness
        existing = self.get_by_username(username)
        if existing:
            raise ConflictError(f"用户名 {username} 已存在")

        # Check email uniqueness if provided
        if email:
            existing = self.get_by_email(email)
            if existing:
                raise ConflictError(f"邮箱 {email} 已存在")

        user = User(
            username=username,
            password_hash=password_hash,
            email=email,
            role=role,
        )
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user

    def update(self, user_id: int, **kwargs) -> User:
        """Update user fields"""
        user = self.get_by_id(user_id)

        # Check email uniqueness if being updated
        if "email" in kwargs and kwargs["email"] != user.email:
            if kwargs["email"]:
                existing = self.get_by_email(kwargs["email"])
                if existing:
                    raise ConflictError(f"邮箱 {kwargs['email']} 已存在")

        # Update only provided fields
        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)

        self.db.flush()
        self.db.refresh(user)
        return user

    def delete(self, user_id: int) -> None:
        """Delete a user"""
        user = self.get_by_id(user_id)
        self.db.delete(user)
        self.db.flush()

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate user by username and password"""
        user = self.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
    ) -> list[User]:
        """List users with optional filtering"""
        query = select(User)
        if role:
            query = query.where(User.role == role)
        query = query.offset(skip).limit(limit)
        result = self.db.execute(query)
        return list(result.scalars().all())