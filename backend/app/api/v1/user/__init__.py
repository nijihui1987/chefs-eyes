"""用户域 API"""
from app.api.v1.user.profile import router as profile_router
from app.api.v1.user.management import router as management_router

__all__ = ["profile_router", "management_router"]