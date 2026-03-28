"""存储后端抽象基类"""
from abc import ABC, abstractmethod
from typing import Optional


class StorageBackend(ABC):
    """存储后端抽象基类"""

    @abstractmethod
    async def upload(self, file_content: bytes, path: str, content_type: str) -> str:
        """上传文件

        Args:
            file_content: 文件内容
            path: 存储路径（如 'images/dish/photo.jpg'）
            content_type: MIME 类型（如 'image/jpeg'）

        Returns:
            str: 文件访问 URL
        """

    @abstractmethod
    async def download(self, path: str) -> bytes:
        """下载文件

        Args:
            path: 存储路径

        Returns:
            bytes: 文件内容
        """

    @abstractmethod
    async def delete(self, path: str) -> bool:
        """删除文件

        Args:
            path: 存储路径

        Returns:
            bool: 是否删除成功
        """

    @abstractmethod
    def get_url(self, path: str) -> str:
        """获取文件访问 URL

        Args:
            path: 存储路径

        Returns:
            str: 文件访问 URL
        """

    async def exists(self, path: str) -> bool:
        """检查文件是否存在

        Args:
            path: 存储路径

        Returns:
            bool: 文件是否存在
        """
        try:
            await self.download(path)
            return True
        except FileNotFoundError:
            return True  # Download raises FileNotFoundError if not exists
        except Exception:
            return False
