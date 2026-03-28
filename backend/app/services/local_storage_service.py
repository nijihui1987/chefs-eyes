"""本地存储服务"""
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.core.config import settings


class LocalStorageService:
    """本地文件存储服务"""

    def __init__(
        self,
        base_path: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """初始化本地存储服务

        Args:
            base_path: 本地存储根目录路径，默认从环境变量读取
            base_url: 访问基础 URL，默认从环境变量读取
        """
        self.base_path = base_path or os.getenv("STORAGE_LOCAL_PATH", "/var/www/asher2016.cn")
        self.base_url = base_url or os.getenv("STORAGE_BASE_URL", "https://www.asher2016.cn")

    def _ensure_dir(self, dir_path: str) -> None:
        """确保目录存在"""
        os.makedirs(dir_path, exist_ok=True)

    def _get_file_path(self, object_key: str) -> str:
        """获取文件的完整本地路径"""
        # 安全检查：防止路径遍历攻击
        safe_key = object_key.lstrip("/")
        if ".." in safe_key:
            raise ValueError("Invalid path: cannot use '..' in object key")
        return os.path.join(self.base_path, safe_key)

    def upload_file(self, object_key: str, file_path: str, content_type: Optional[str] = None) -> dict:
        """上传本地文件到本地存储

        Args:
            object_key: 存储路径（如 'uploads/1/photo.jpg'）
            file_path: 本地文件路径
            content_type: MIME 类型

        Returns:
            dict: 包含上传结果的字典
        """
        try:
            # 读取文件内容
            with open(file_path, 'rb') as f:
                data = f.read()

            return self.upload_data(object_key, data, content_type)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "object_key": object_key,
            }

    def upload_data(self, object_key: str, data: bytes, content_type: Optional[str] = None) -> dict:
        """上传数据到本地存储

        Args:
            object_key: 存储路径
            data: 二进制数据
            content_type: MIME 类型

        Returns:
            dict: 包含上传结果的字典
        """
        try:
            file_path = self._get_file_path(object_key)

            # 确保目录存在
            self._ensure_dir(os.path.dirname(file_path))

            # 写入文件
            with open(file_path, 'wb') as f:
                f.write(data)

            # 构建访问 URL
            object_url = f"{self.base_url}/{object_key.lstrip('/')}"

            return {
                "success": True,
                "object_key": object_key,
                "object_url": object_url,
                "local_path": file_path,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "object_key": object_key,
            }

    def upload_image_bytes(self, data: bytes, object_key: str) -> str:
        """上传图片字节数据，返回公开访问 URL

        Args:
            data: 图片二进制数据
            object_key: 存储路径

        Returns:
            str: 公开访问 URL
        """
        result = self.upload_data(object_key, data)
        if result.get("success"):
            return result["object_url"]
        raise Exception(f"上传图片失败: {result.get('error', 'Unknown error')}")

    def download_file(self, object_key: str, file_path: str) -> dict:
        """从本地存储下载文件到本地

        Args:
            object_key: 存储路径
            file_path: 本地保存路径

        Returns:
            dict: 包含下载结果的字典
        """
        try:
            source_path = self._get_file_path(object_key)

            if not os.path.exists(source_path):
                return {
                    "success": False,
                    "error": "File not found",
                    "object_key": object_key,
                }

            # 确保目标目录存在
            self._ensure_dir(os.path.dirname(file_path))

            # 复制文件
            with open(source_path, 'rb') as src:
                with open(file_path, 'wb') as dst:
                    dst.write(src.read())

            return {
                "success": True,
                "object_key": object_key,
                "file_path": file_path,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "object_key": object_key,
            }

    def download_data(self, object_key: str) -> dict:
        """从本地存储下载数据到内存

        Args:
            object_key: 存储路径

        Returns:
            dict: 包含下载结果的字典
        """
        try:
            file_path = self._get_file_path(object_key)

            if not os.path.exists(file_path):
                return {
                    "success": False,
                    "error": "File not found",
                    "object_key": object_key,
                }

            with open(file_path, 'rb') as f:
                data = f.read()

            return {
                "success": True,
                "object_key": object_key,
                "data": data,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "object_key": object_key,
            }

    def get_public_url(self, object_key: str) -> str:
        """获取公开访问 URL

        Args:
            object_key: 存储路径

        Returns:
            str: 公开访问 URL
        """
        return f"{self.base_url}/{object_key.lstrip('/')}"

    def delete_file(self, object_key: str) -> dict:
        """删除本地存储文件

        Args:
            object_key: 存储路径

        Returns:
            dict: 包含删除结果的字典
        """
        try:
            file_path = self._get_file_path(object_key)

            if os.path.exists(file_path):
                os.remove(file_path)
                return {
                    "success": True,
                    "object_key": object_key,
                }
            else:
                return {
                    "success": False,
                    "error": "File not found",
                    "object_key": object_key,
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "object_key": object_key,
            }

    def file_exists(self, object_key: str) -> bool:
        """检查文件是否存在

        Args:
            object_key: 存储路径

        Returns:
            bool: 文件是否存在
        """
        file_path = self._get_file_path(object_key)
        return os.path.exists(file_path)

    def list_files(self, prefix: str = "", max_keys: int = 100) -> list[dict]:
        """列出目录下的文件

        Args:
            prefix: 文件路径前缀
            max_keys: 最大返回数量

        Returns:
            list[dict]: 文件列表
        """
        files = []
        base_dir = os.path.join(self.base_path, prefix.lstrip("/"))

        if not os.path.exists(base_dir):
            return files

        for root, dirs, filenames in os.walk(base_dir):
            for filename in filenames:
                if len(files) >= max_keys:
                    break
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, self.base_path)
                stat = os.stat(full_path)
                files.append({
                    "key": rel_path,
                    "size": stat.st_size,
                    "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
            if len(files) >= max_keys:
                break

        return files


# 单例模式的本地存储 Service 实例
_local_storage_service: Optional[LocalStorageService] = None


def get_local_storage_service() -> LocalStorageService:
    """获取本地存储 Service 单例实例

    Returns:
        LocalStorageService: 本地存储服务实例
    """
    global _local_storage_service
    if _local_storage_service is None:
        _local_storage_service = LocalStorageService()
    return _local_storage_service
