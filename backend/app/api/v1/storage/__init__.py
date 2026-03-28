"""存储域 API"""
from app.api.v1.storage.oss import router as oss_router
from app.api.v1.storage.gallery import router as gallery_router

__all__ = ["oss_router", "gallery_router"]