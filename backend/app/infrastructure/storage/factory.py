"""存储工厂函数"""
from typing import Optional

from app.core.config import settings
from app.infrastructure.storage.base import StorageBackend
from app.infrastructure.storage.oss import OSSStorage
from app.infrastructure.storage.local import LocalStorage

# 存储模式枚举
STORAGE_MODE_OSS = "oss"
STORAGE_MODE_LOCAL = "local"
STORAGE_MODE_BOTH = "both"

# 单例实例
_storage_instance: Optional[StorageBackend] = None


def get_storage() -> StorageBackend:
    """根据配置返回存储后端实例

    Returns:
        StorageBackend: 存储后端实例（OSS 或本地存储）
    """
    global _storage_instance

    if _storage_instance is not None:
        return _storage_instance

    storage_mode = settings.STORAGE_MODE.lower()

    if storage_mode == STORAGE_MODE_OSS:
        _storage_instance = OSSStorage()
    elif storage_mode == STORAGE_MODE_LOCAL:
        _storage_instance = LocalStorage()
    elif storage_mode == STORAGE_MODE_BOTH:
        # both 模式下返回 OSS 存储（本地作为备份）
        try:
            _storage_instance = OSSStorage()
        except ValueError:
            _storage_instance = LocalStorage()
    else:
        raise ValueError(f"Invalid STORAGE_MODE: {storage_mode}")

    return _storage_instance


def reset_storage() -> None:
    """重置存储实例（用于测试或配置更改后）"""
    global _storage_instance
    _storage_instance = None
