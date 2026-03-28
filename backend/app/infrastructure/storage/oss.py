"""阿里云 OSS 存储实现"""
import os
from typing import Optional

import oss2

from app.core.config import settings
from app.infrastructure.storage.base import StorageBackend


class OSSStorage(StorageBackend):
    """阿里云 OSS 存储后端"""

    def __init__(
        self,
        bucket: Optional[str] = None,
        endpoint: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
    ):
        """初始化 OSS 存储

        Args:
            bucket: Bucket 名称，默认从配置读取
            endpoint: OSS 终端节点，默认从配置读取
            access_key: 访问密钥 ID，默认从配置读取
            secret_key: 访问密钥 Secret，默认从配置读取
        """
        self.bucket_name = bucket or settings.ALIYUN_OSS_BUCKET
        self.endpoint = endpoint or settings.ALIYUN_OSS_ENDPOINT
        self.access_key_id = access_key or settings.ALIYUN_ACCESS_KEY_ID
        self.access_key_secret = secret_key or settings.ALIYUN_ACCESS_KEY_SECRET

        if not all([self.access_key_id, self.access_key_secret, self.bucket_name, self.endpoint]):
            raise ValueError("OSS configuration is incomplete. Please check environment variables.")

        # 初始化认证
        auth = oss2.Auth(self.access_key_id, self.access_key_secret)
        # 初始化 Bucket
        self.bucket = oss2.Bucket(auth, self.endpoint, self.bucket_name)

    async def upload(self, file_content: bytes, path: str, content_type: str) -> str:
        """上传文件到 OSS

        Args:
            file_content: 文件内容
            path: 存储路径
            content_type: MIME 类型

        Returns:
            str: 文件访问 URL
        """
        headers = {"Content-Type": content_type} if content_type else {}

        result = await oss2.api_utils.async_call(
            self.bucket.put_object,
            path,
            file_content,
            headers=headers if headers else None,
        )

        if result.status != 200:
            raise Exception(f"Failed to upload to OSS: {result.status}")

        return self.get_url(path)

    async def download(self, path: str) -> bytes:
        """从 OSS 下载文件

        Args:
            path: 存储路径

        Returns:
            bytes: 文件内容
        """
        result = await oss2.api_utils.async_call(self.bucket.get_object, path)

        if result.status != 200:
            raise FileNotFoundError(f"File not found in OSS: {path}")

        return result.read()

    async def delete(self, path: str) -> bool:
        """删除 OSS 文件

        Args:
            path: 存储路径

        Returns:
            bool: 是否删除成功
        """
        result = await oss2.api_utils.async_call(self.bucket.delete_object, path)
        return result.status in (200, 204)

    def get_url(self, path: str) -> str:
        """获取 OSS 文件访问 URL

        Args:
            path: 存储路径

        Returns:
            str: 文件访问 URL
        """
        return f"https://{self.bucket_name}.{self.endpoint}/{path}"

    def sign_url(self, path: str, expires: int = 3600) -> str:
        """生成签名 URL（用于私有 Bucket 访问）

        Args:
            path: 存储路径
            expires: URL 过期时间（秒），默认 1 小时

        Returns:
            str: 签名 URL
        """
        return self.bucket.sign_url("GET", path, expires)

    async def list_files(self, prefix: str = "", max_keys: int = 100) -> list[dict]:
        """列出目录下的文件

        Args:
            prefix: 文件路径前缀
            max_keys: 最大返回数量

        Returns:
            list[dict]: 文件列表
        """
        files = []
        for obj in oss2.ObjectIterator(self.bucket, prefix=prefix, max_keys=max_keys):
            files.append({
                "key": obj.key,
                "size": obj.size,
                "last_modified": obj.last_modified,
                "etag": obj.etag,
            })
        return files
