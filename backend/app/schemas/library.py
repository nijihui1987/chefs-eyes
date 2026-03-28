"""图库 Schema"""
from datetime import datetime

from pydantic import BaseModel, Field


class ImageBase(BaseModel):
    """图库图片基础"""
    url: str
    tags: list[str] = []
    vector_status: str = "pending_tags"


class ImageCreate(ImageBase):
    """创建图库图片"""
    pass


class ImageUpdate(BaseModel):
    """更新图库图片"""
    tags: list[str] | None = None


class ImageResponse(ImageBase):
    """图库图片响应"""
    id: str
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ImageListResponse(BaseModel):
    """图库图片列表响应"""
    images: list[ImageResponse]
    total: int
    page: int
    page_size: int


class ImageUploadResponse(BaseModel):
    """图片上传响应"""
    id: str
    url: str
    tags: list[str] = []
    vector_status: str
    created_at: datetime
    updated_at: datetime


class GenerateTagsResponse(BaseModel):
    """生成标签响应"""
    id: str
    tags: list[str]
    vector_status: str


class VectorizeResponse(BaseModel):
    """向量化响应"""
    id: str
    tags: list[str]
    vector_status: str