"""图库 Repository"""
from __future__ import annotations

import json
from typing import TYPE_CHECKING
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.library import LibraryImage, VectorStatus


class LibraryRepository:
    """图库数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, image_id: str) -> LibraryImage:
        """根据 ID 获取图片"""
        result = self.db.execute(
            select(LibraryImage).where(LibraryImage.id == image_id)
        )
        image = result.scalar_one_or_none()
        if not image:
            raise NotFoundError(f"图片 ID {image_id} 不存在")
        return image

    def create(self, url: str, tags: list[str] = None, vector_status: str = VectorStatus.PENDING_TAGS.value) -> LibraryImage:
        """创建图片记录"""
        image = LibraryImage(
            url=url,
            tags=json.dumps(tags or [], ensure_ascii=False),
            vector_status=vector_status,
        )
        self.db.add(image)
        self.db.flush()
        self.db.refresh(image)
        return image

    def update(self, image_id: str, **kwargs) -> LibraryImage:
        """更新图片"""
        image = self.get_by_id(image_id)

        for key, value in kwargs.items():
            if value is not None and hasattr(image, key):
                if key == "tags":
                    setattr(image, key, json.dumps(value, ensure_ascii=False))
                else:
                    setattr(image, key, value)

        self.db.flush()
        self.db.refresh(image)
        return image

    def delete(self, image_id: str) -> None:
        """删除图片"""
        image = self.get_by_id(image_id)
        self.db.delete(image)
        self.db.commit()

    def list(self, skip: int = 0, limit: int = 20) -> tuple[list[LibraryImage], int]:
        """获取图片列表"""
        # 获取总数
        count_result = self.db.execute(
            select(func.count(LibraryImage.id))
        )
        total = count_result.scalar()

        # 获取列表
        result = self.db.execute(
            select(LibraryImage)
            .offset(skip)
            .limit(limit)
            .order_by(LibraryImage.created_at.desc())
        )
        images = list(result.scalars().all())

        return images, total

    def update_tags(self, image_id: str, tags: list[str]) -> LibraryImage:
        """更新标签"""
        return self.update(image_id, tags=tags)

    def update_vector_status(self, image_id: str, vector_status: str, error_message: str = None) -> LibraryImage:
        """更新向量状态"""
        return self.update(image_id, vector_status=vector_status, error_message=error_message)