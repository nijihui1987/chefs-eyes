"""OSS Schema"""
from pydantic import BaseModel


class OSSUploadRequest(BaseModel):
    """OSS 上传请求"""
    folder: str = "uploads"  # uploads, generated, thumbnails, library
    filename: str | None = None  # 可选，自动生成


class OSSUploadResponse(BaseModel):
    """OSS 上传响应"""
    url: str  # 完整 URL
    path: str  # OSS 存储路径