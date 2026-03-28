"""健康检查 API"""
from fastapi import APIRouter

from app.core.database import engine


router = APIRouter(tags=["健康检查"])


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@router.get("/health/db")
async def db_health_check():
    """数据库健康检查"""
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}