"""核心业务域 API"""
from app.api.v1.business.masterpiece import router as masterpiece_router
from app.api.v1.business.billing import router as billing_router
from app.api.v1.business.library import router as library_router

__all__ = ["masterpiece_router", "billing_router", "library_router"]