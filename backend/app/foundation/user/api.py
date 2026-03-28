"""User API Routes

This module provides API routes for user authentication and management.
Routes are prefixed with /api/core/auth and /api/core/users.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, Cookie
from sqlalchemy.orm import Session

from app.core.database.session import get_db
from app.core.security import (
    set_refresh_token_cookie,
    set_access_token_cookie,
    clear_refresh_token_cookie,
    clear_access_token_cookie,
)
from app.foundation.user.schema import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    TokenResponse,
    RefreshTokenRequest,
    MessageResponse,
)
from app.foundation.user.service import AuthService, UserService
from app.foundation.user.deps import get_current_user, require_admin

# Create routers
auth_router = APIRouter(prefix="/auth", tags=["认证"])
users_router = APIRouter(prefix="/users", tags=["用户"])


# Auth routes
@auth_router.post("/register", response_model=TokenResponse)
async def register(
    request: UserCreate,
    response: Response,
    db: Session = Depends(get_db),
):
    """Register a new user"""
    service = AuthService(db)
    user = await service.register(
        username=request.username,
        password=request.password,
        email=request.email,
    )

    # Create tokens for the new user
    result = await service.login(request.username, request.password)

    # Set cookies
    set_refresh_token_cookie(response, result.refresh_token)
    set_access_token_cookie(response, result.access_token)

    return result


@auth_router.post("/login", response_model=TokenResponse)
async def login(
    request: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
):
    """Login user"""
    service = AuthService(db)
    result = await service.login(request.username, request.password)

    # Set cookies
    set_refresh_token_cookie(response, result.refresh_token)
    set_access_token_cookie(response, result.access_token)

    return result


@auth_router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Refresh access token"""
    service = AuthService(db)
    result = await service.refresh_token(request.refresh_token or "")

    # Set new cookies
    set_refresh_token_cookie(response, result.refresh_token)
    set_access_token_cookie(response, result.access_token)

    return result


@auth_router.post("/logout", response_model=MessageResponse)
async def logout(
    response: Response,
    current_user: UserResponse = Depends(get_current_user),
):
    """Logout user"""
    # Clear cookies
    clear_access_token_cookie(response)
    clear_refresh_token_cookie(response)

    return MessageResponse(message="登出成功")


# User routes
@users_router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: UserResponse = Depends(get_current_user),
):
    """Get current user profile"""
    return current_user


@users_router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    request: UserUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update current user profile"""
    service = UserService(db)
    updated_user = await service.update_profile(
        user_id=current_user.id,
        email=request.email,
        nickname=request.nickname,
        real_name=request.real_name,
        position=request.position,
        company_name=request.company_name,
        notes=request.notes,
    )
    return updated_user


# Admin routes
@users_router.get("/", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    role: str | None = None,
    _: UserResponse = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """List all users (admin only)"""
    service = UserService(db)
    users = await service.list_users(skip=skip, limit=limit, role=role)
    return users


@users_router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: int,
    _: UserResponse = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Delete a user (admin only)"""
    service = UserService(db)
    await service.delete_user(user_id)
    return MessageResponse(message="用户删除成功")