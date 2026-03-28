"""数据库配置

从环境变量读取数据库连接信息，支持 .env 文件配置。
"""
from functools import lru_cache
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """数据库配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 数据库连接 URL
    # 格式: mysql+pymysql://user:password@host:port/database
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/restaurant_visual"

    # 连接池配置
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_RECYCLE: int = 3600
    DB_POOL_PRE_PING: bool = True

    # Echo SQL for debugging
    DB_ECHO: bool = False

    @property
    def engine_kwargs(self) -> dict[str, Any]:
        """获取引擎关键字参数"""
        return {
            "echo": self.DB_ECHO,
            "pool_pre_ping": self.DB_POOL_PRE_PING,
            "pool_size": self.DB_POOL_SIZE,
            "max_overflow": self.DB_MAX_OVERFLOW,
            "pool_recycle": self.DB_POOL_RECYCLE,
        }


@lru_cache
def get_database_settings() -> DatabaseSettings:
    """获取数据库配置（单例）"""
    return DatabaseSettings()