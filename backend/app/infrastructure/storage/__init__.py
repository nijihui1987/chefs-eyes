"""存储服务模块

支持 OSS（阿里云）和本地存储两种模式
"""
from app.infrastructure.storage.base import StorageBackend
from app.infrastructure.storage.oss import OSSStorage
from app.infrastructure.storage.local import LocalStorage
from app.infrastructure.storage.factory import get_storage

__all__ = [
    "StorageBackend",
    "OSSStorage",
    "LocalStorage",
    "get_storage",
]
