"""系统域 API"""
from app.api.v1.system.config import router as config_router
from app.api.v1.system.health import router as health_router
from app.api.v1.system.vector import router as vector_router
from app.api.v1.system.operation_log import router as operation_log_router

__all__ = ["config_router", "health_router", "vector_router", "operation_log_router"]