"""User Foundation Module

This module provides the user system foundation including:
- User model and role definitions
- Pydantic schemas for request/response
- Repository for data access
- Service for business logic
- API routes
- Dependency injection utilities
"""

from app.foundation.user.model import User, UserRole
from app.foundation.user.schema import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    TokenResponse,
)
from app.foundation.user.service import UserService, AuthService
from app.foundation.user.deps import get_current_user, require_admin, require_vip
from app.foundation.user.api import auth_router, users_router

__all__ = [
    # Model
    "User",
    "UserRole",
    # Schema
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserUpdate",
    "TokenResponse",
    # Service
    "UserService",
    "AuthService",
    # Deps
    "get_current_user",
    "require_admin",
    "require_vip",
    # Routers
    "auth_router",
    "users_router",
]