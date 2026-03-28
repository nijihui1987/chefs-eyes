"""阿里云 OSS Service"""
import os
from typing import Optional

import oss2

from app.core.config import settings


class OSSService:
    """阿里云 OSS 服务"""

    def __init__(
        self,
        access_key_id: Optional[str] = None,
        access_key_secret: Optional[str] = None,
        bucket_name: Optional[str] = None,
        endpoint: Optional[str] = None,
    ):
        """初始化 OSS 服务

        Args:
            access_key_id: 访问密钥 ID，默认从 settings 读取
            access_key_secret: 访问密钥 Secret，默认从 settings 读取
            bucket_name: Bucket 名称，默认从 settings 读取
            endpoint: OSS 终端节点，默认从 settings 读取
        """
        self.access_key_id = access_key_id or settings.ALIYUN_ACCESS_KEY_ID or ""
        self.access_key_secret = access_key_secret or settings.ALIYUN_ACCESS_KEY_SECRET or ""
        self.bucket_name = bucket_name or settings.ALIYUN_OSS_BUCKET or ""
        self.endpoint = endpoint or settings.ALIYUN_OSS_ENDPOINT or ""

        if not all([self.access_key_id, self.access_key_secret, self.bucket_name, self.endpoint]):
            raise ValueError("OSS configuration is incomplete. Please check environment variables.")

        # 初始化认证
        auth = oss2.Auth(self.access_key_id, self.access_key_secret)
        # 初始化 Bucket
        self.bucket = oss2.Bucket(auth, self.endpoint, self.bucket_name)

    def upload_file(self, object_key: str, file_path: str, content_type: Optional[str] = None) -> dict:
        """上传本地文件到 OSS

        Args:
            object_key: OSS 存储路径（如 'images/dish/20260321.jpg'）
            file_path: 本地文件路径
            content_type: MIME 类型，如 'image/jpeg'

        Returns:
            dict: 包含上传结果的字典
        """
        headers = {}
        if content_type:
            headers["Content-Type"] = content_type

        result = self.bucket.put_object_from_file(object_key, file_path, headers=headers if headers else None)

        return {
            "success": result.status == 200,
            "status": result.status,
            "etag": result.etag,
            "object_key": object_key,
            "object_url": f"https://{self.bucket_name}.{self.endpoint}/{object_key}",
        }

    def upload_data(self, object_key: str, data: bytes, content_type: Optional[str] = None) -> dict:
        """上传数据到 OSS

        Args:
            object_key: OSS 存储路径
            data: 二进制数据
            content_type: MIME 类型

        Returns:
            dict: 包含上传结果的字典
        """
        headers = {}
        if content_type:
            headers["Content-Type"] = content_type

        result = self.bucket.put_object(object_key, data, headers=headers if headers else None)

        return {
            "success": result.status == 200,
            "status": result.status,
            "etag": result.etag,
            "object_key": object_key,
            "object_url": f"https://{self.bucket_name}.{self.endpoint}/{object_key}",
        }

    def upload_image_bytes(self, data: bytes, object_key: str) -> str:
        """上传图片字节数据到 OSS，返回公开访问 URL

        Args:
            data: 图片二进制数据
            object_key: OSS 存储路径

        Returns:
            str: 公开访问 URL
        """
        result = self.bucket.put_object(object_key, data)
        if result.status == 200:
            return f"https://{self.bucket_name}.{self.endpoint}/{object_key}"
        raise Exception(f"上传图片失败: {result.status}")

    def download_file(self, object_key: str, file_path: str) -> dict:
        """从 OSS 下载文件到本地

        Args:
            object_key: OSS 存储路径
            file_path: 本地保存路径

        Returns:
            dict: 包含下载结果的字典
        """
        result = self.bucket.get_object_to_file(object_key, file_path)

        return {
            "success": result.status == 200,
            "status": result.status,
            "etag": result.etag,
            "file_path": file_path,
        }

    def download_data(self, object_key: str) -> dict:
        """从 OSS 下载数据到内存

        Args:
            object_key: OSS 存储路径

        Returns:
            dict: 包含下载结果的字典
        """
        result = self.bucket.get_object(object_key)

        return {
            "success": result.status == 200,
            "status": result.status,
            "etag": result.etag,
            "data": result.read(),
        }

    def sign_url(self, object_key: str, expires: int = 3600) -> str:
        """生成签名 URL（用于私有 Bucket 访问）

        Args:
            object_key: OSS 存储路径
            expires: URL 过期时间（秒），默认 1 小时

        Returns:
            str: 签名 URL
        """
        return self.bucket.sign_url("GET", object_key, expires)

    def get_public_url(self, object_key: str) -> str:
        """获取公开访问 URL

        Args:
            object_key: OSS 存储路径

        Returns:
            str: 公开访问 URL
        """
        return f"https://{self.bucket_name}.{self.endpoint}/{object_key}"

    def delete_file(self, object_key: str) -> dict:
        """删除 OSS 文件

        Args:
            object_key: OSS 存储路径

        Returns:
            dict: 包含删除结果的字典
        """
        result = self.bucket.delete_object(object_key)

        return {
            "success": result.status == 204,
            "status": result.status,
            "object_key": object_key,
        }

    def file_exists(self, object_key: str) -> bool:
        """检查文件是否存在

        Args:
            object_key: OSS 存储路径

        Returns:
            bool: 文件是否存在
        """
        return self.bucket.object_exists(object_key)

    def list_files(self, prefix: str = "", max_keys: int = 100) -> list[dict]:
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


# 单例模式的 OSS Service 实例
_oss_service: Optional[OSSService] = None


def get_oss_service() -> OSSService:
    """获取 OSS Service 单例实例

    Returns:
        OSSService: OSS 服务实例
    """
    global _oss_service
    if _oss_service is None:
        _oss_service = OSSService()
    return _oss_service


# 全局单例实例（延迟初始化）
oss_service = None


def get_oss_instance() -> Optional[OSSService]:
    """获取 OSS Service 全局实例（用于不需要提前初始化的场景）"""
    global oss_service
    if oss_service is None:
        try:
            oss_service = OSSService()
        except ValueError:
            return None
    return oss_service
