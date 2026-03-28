"""认证域 API"""
from app.api.v1.auth.login import router as login_router
from app.api.v1.auth.register import router as register_router
from app.api.v1.auth.token import router as token_router

__all__ = ["login_router", "register_router", "token_router"]