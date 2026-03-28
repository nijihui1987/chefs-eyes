"""统一存储服务

支持阿里云 OSS 和本地存储两种模式
"""
import os
from typing import Optional

from app.core.config import settings
from app.services.oss_service import OSSService, get_oss_instance
from app.services.local_storage_service import LocalStorageService, get_local_storage_service


class StorageService:
    """统一存储服务"""

    # 存储模式枚举
    MODE_OSS = "oss"
    MODE_LOCAL = "local"
    MODE_BOTH = "both"

    def __init__(self):
        """初始化统一存储服务"""
        # 使用 settings 中的配置
        self.storage_mode = settings.STORAGE_MODE
        self._oss_service: Optional[OSSService] = None
        self._local_service: Optional[LocalStorageService] = None

    @property
    def oss_service(self) -> Optional[OSSService]:
        """获取 OSS 服务实例（延迟初始化）"""
        if self._oss_service is None and self.storage_mode in (self.MODE_OSS, self.MODE_BOTH):
            self._oss_service = get_oss_instance()
        return self._oss_service

    @property
    def local_service(self) -> Optional[LocalStorageService]:
        """获取本地存储服务实例（延迟初始化）"""
        if self._local_service is None and self.storage_mode in (self.MODE_LOCAL, self.MODE_BOTH):
            self._local_service = get_local_storage_service()
        return self._local_service

    def upload_data(
        self,
        object_key: str,
        data: bytes,
        content_type: Optional[str] = None,
    ) -> dict:
        """上传数据到存储

        Args:
            object_key: 存储路径
            data: 二进制数据
            content_type: MIME 类型

        Returns:
            dict: 包含上传结果的字典
            - success: 是否成功
            - url: 访问 URL（本地存储优先）
            - oss_url: OSS URL（仅 both 模式）
            - object_key: 存储路径
        """
        result = {
            "success": True,
            "object_key": object_key,
        }

        # 上传到本地
        if self.storage_mode in (self.MODE_LOCAL, self.MODE_BOTH):
            if self.local_service:
                local_result = self.local_service.upload_data(object_key, data, content_type)
                result["url"] = local_result.get("object_url", "")
                result["local_path"] = local_result.get("local_path", "")
            else:
                result["success"] = False
                result["error"] = "Local storage not available"

        # 上传到 OSS
        if self.storage_mode in (self.MODE_OSS, self.MODE_BOTH):
            if self.oss_service:
                oss_result = self.oss_service.upload_data(object_key, data, content_type)
                result["oss_url"] = oss_result.get("object_url", "")
                if self.storage_mode == self.MODE_OSS:
                    result["url"] = oss_result.get("object_url", "")
                result["success"] = result["success"] and oss_result.get("success", False)
            elif self.storage_mode == self.MODE_OSS:
                result["success"] = False
                result["error"] = "OSS not available"

        return result

    def upload_file(
        self,
        object_key: str,
        file_path: str,
        content_type: Optional[str] = None,
    ) -> dict:
        """上传本地文件到存储

        Args:
            object_key: 存储路径
            file_path: 本地文件路径
            content_type: MIME 类型

        Returns:
            dict: 包含上传结果的字典
        """
        result = {
            "success": True,
            "object_key": object_key,
        }

        # 上传到本地
        if self.storage_mode in (self.MODE_LOCAL, self.MODE_BOTH):
            if self.local_service:
                local_result = self.local_service.upload_file(object_key, file_path, content_type)
                result["url"] = local_result.get("object_url", "")
                result["success"] = local_result.get("success", False)
            else:
                result["success"] = False
                result["error"] = "Local storage not available"

        # 上传到 OSS
        if self.storage_mode in (self.MODE_OSS, self.MODE_BOTH):
            if self.oss_service:
                oss_result = self.oss_service.upload_file(object_key, file_path, content_type)
                result["oss_url"] = oss_result.get("object_url", "")
                if self.storage_mode == self.MODE_OSS:
                    result["url"] = oss_result.get("object_url", "")
                    result["success"] = oss_result.get("success", False)
            elif self.storage_mode == self.MODE_OSS:
                result["success"] = False
                result["error"] = "OSS not available"

        return result

    def get_public_url(self, object_key: str) -> str:
        """获取公开访问 URL

        Args:
            object_key: 存储路径

        Returns:
            str: 公开访问 URL
        """
        if self.storage_mode == self.MODE_LOCAL:
            if self.local_service:
                return self.local_service.get_public_url(object_key)
        elif self.storage_mode == self.MODE_OSS:
            if self.oss_service:
                return self.oss_service.get_public_url(object_key)
        elif self.storage_mode == self.MODE_BOTH:
            # both 模式优先返回本地 URL
            if self.local_service:
                return self.local_service.get_public_url(object_key)
            elif self.oss_service:
                return self.oss_service.get_public_url(object_key)

        return ""

    def delete_file(self, object_key: str) -> dict:
        """删除文件

        Args:
            object_key: 存储路径

        Returns:
            dict: 包含删除结果的字典
        """
        result = {"success": True, "object_key": object_key}

        if self.storage_mode in (self.MODE_LOCAL, self.MODE_BOTH):
            if self.local_service:
                local_result = self.local_service.delete_file(object_key)
                if not local_result.get("success"):
                    result["success"] = False
                    result["local_error"] = local_result.get("error")

        if self.storage_mode in (self.MODE_OSS, self.MODE_BOTH):
            if self.oss_service:
                oss_result = self.oss_service.delete_file(object_key)
                if not oss_result.get("success"):
                    result["success"] = False
                    result["oss_error"] = oss_result.get("error")

        return result

    def file_exists(self, object_key: str) -> bool:
        """检查文件是否存在

        Args:
            object_key: 存储路径

        Returns:
            bool: 文件是否存在
        """
        if self.storage_mode == self.MODE_LOCAL:
            if self.local_service:
                return self.local_service.file_exists(object_key)
        elif self.storage_mode == self.MODE_OSS:
            if self.oss_service:
                return self.oss_service.file_exists(object_key)
        elif self.storage_mode == self.MODE_BOTH:
            if self.local_service and self.local_service.file_exists(object_key):
                return True
            if self.oss_service and self.oss_service.file_exists(object_key):
                return True

        return False


# 单例实例
_storage_service: Optional[StorageService] = None


def get_storage_service() -> StorageService:
    """获取统一存储服务单例实例"""
    global _storage_service
    if _storage_service is None:
        _storage_service = StorageService()
    return _storage_service
