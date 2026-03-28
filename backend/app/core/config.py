"""应用配置管理"""
import json
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_cors_origins(value: str) -> list[str]:
    """解析 CORS_ORIGINS"""
    if not value:
        return []
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return [v.strip() for v in value.split(",") if v.strip()]


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # 忽略额外配置
    )

    # 数据库
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/restaurant_visual"

    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_COOKIE_NAME: str = "refresh_token"
    REFRESH_TOKEN_COOKIE_SECURE: bool = True
    REFRESH_TOKEN_COOKIE_SAMESITE: str = "lax"

    # 静态文件
    STATIC_DIR: str = "static"
    DEFAULT_AVATAR_PATH: str = "/static/images/default_avatar.svg"

    # 日志
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    # CORS
    CORS_ORIGINS: str = '["http://localhost:5174","http://127.0.0.1:5174"]'

    # 火山引擎方舟
    VOLC_ARK_API_KEY: str = ""
    VOLC_ARK_ENDPOINT: str = "https://ark.cn-beijing.volces.com/api/v3"
    VOLC_IMAGE_MODEL: str = "doubao-seedream-5-0-260128"

    # 火山引擎veImageX
    VOLC_IMAGEX_SERVICE_ID: str = ""
    VOLC_IMAGEX_ENDPOINT: str = "https://visual.volcengineapi.com"

    # 阿里百炼
    DASHSCOPE_API_KEY: str = ""

    # 阿里百炼 Embedding
    DASHSCOPE_EMBEDDING_API_KEY: str = ""
    DASHSCOPE_EMBEDDING_ENDPOINT: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    DASHSCOPE_EMBEDDING_MODEL: str = "text-embedding-v2"

    # Qdrant 向量数据库
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: str = ""

    # 阿里云 OSS
    ALIYUN_ACCESS_KEY_ID: str = ""
    ALIYUN_ACCESS_KEY_SECRET: str = ""
    ALIYUN_OSS_BUCKET: str = ""
    ALIYUN_OSS_ENDPOINT: str = ""

    # 存储配置
    STORAGE_MODE: str = "oss"  # oss | local | both
    STORAGE_LOCAL_PATH: str = "/var/www/asher2016.cn"
    STORAGE_BASE_URL: str = "https://www.asher2016.cn"

    # 背景图配置
    BACKGROUND_IMAGE_URL: str = "https://www.asher2016.cn/bgpic/images/pic"  # 原图目录
    BACKGROUND_THUMB_URL: str = "https://www.asher2016.cn/bgpic/thumb_pic"  # 缩略图目录

    def get_cors_origins(self) -> list[str]:
        return parse_cors_origins(self.CORS_ORIGINS)


settings = Settings()
