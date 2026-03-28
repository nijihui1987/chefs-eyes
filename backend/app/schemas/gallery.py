"""图库 Schema"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class GalleryImageItem(BaseModel):
    """图库图片项"""
    id: str
    url: str
    type: str  # 'original' / 'generated'
    task_id: str
    dish_name: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class GalleryResponse(BaseModel):
    """图库响应"""
    original_images: list[GalleryImageItem]
    generated_images: list[GalleryImageItem]
    total: int
    page: int
    page_size: int


class DeleteResponse(BaseModel):
    """删除响应"""
    success: bool
    message: str
