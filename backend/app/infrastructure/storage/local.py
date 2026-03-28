"""本地存储实现"""
import os
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.infrastructure.storage.base import StorageBackend


class LocalStorage(StorageBackend):
    """本地存储后端"""

    def __init__(
        self,
        base_path: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """初始化本地存储

        Args:
            base_path: 本地存储根目录，默认从配置读取
            base_url: 访问基础 URL，默认从配置读取
        """
        self.base_path = base_path or settings.STORAGE_LOCAL_PATH
        self.base_url = base_url or settings.STORAGE_BASE_URL

    def _ensure_dir(self, dir_path: str) -> None:
        """确保目录存在"""
        os.makedirs(dir_path, exist_ok=True)

    def _get_file_path(self, path: str) -> str:
        """获取文件的完整本地路径

        Args:
            path: 存储路径

        Returns:
            str: 完整本地路径
        """
        # 安全检查：防止路径遍历攻击
        safe_path = path.lstrip("/")
        if ".." in safe_path:
            raise ValueError("Invalid path: cannot use '..' in object key")
        return os.path.join(self.base_path, safe_path)

    async def upload(self, file_content: bytes, path: str, content_type: str) -> str:
        """上传文件到本地存储

        Args:
            file_content: 文件内容
            path: 存储路径
            content_type: MIME 类型

        Returns:
            str: 文件访问 URL
        """
        file_path = self._get_file_path(path)

        # 确保目录存在
        self._ensure_dir(os.path.dirname(file_path))

        # 写入文件
        with open(file_path, "wb") as f:
            f.write(file_content)

        return self.get_url(path)

    async def download(self, path: str) -> bytes:
        """从本地存储下载文件

        Args:
            path: 存储路径

        Returns:
            bytes: 文件内容
        """
        file_path = self._get_file_path(path)

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {path}")

        with open(file_path, "rb") as f:
            return f.read()

    async def delete(self, path: str) -> bool:
        """删除本地存储文件

        Args:
            path: 存储路径

        Returns:
            bool: 是否删除成功
        """
        file_path = self._get_file_path(path)

        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    def get_url(self, path: str) -> str:
        """获取本地文件访问 URL

        Args:
            path: 存储路径

        Returns:
            str: 文件访问 URL
        """
        return f"{self.base_url}/{path.lstrip('/')}"

    async def list_files(self, prefix: str = "", max_keys: int = 100) -> list[dict]:
        """列出目录下的文件

        Args:
            prefix: 文件路径前缀
            max_keys: 最大返回数量

        Returns:
            list[dict]: 文件列表
        """
        from datetime import datetime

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
