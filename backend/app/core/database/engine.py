"""数据库引擎

创建 SQLAlchemy 引擎实例，配置连接池。
"""
from sqlalchemy import create_engine

from app.core.database.config import get_database_settings


settings = get_database_settings()

engine = create_engine(
    settings.DATABASE_URL,
    **settings.engine_kwargs,
)