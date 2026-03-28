"""User Model

This module provides the User model and UserRole enum.
It re-exports from app.models.user for backward compatibility.
"""

from enum import Enum

from app.models.user import User as UserModel
from app.models.user import UserRole as UserRoleEnum

# Re-export for convenience
User = UserModel
UserRole = UserRoleEnum

__all__ = ["User", "UserRole"]