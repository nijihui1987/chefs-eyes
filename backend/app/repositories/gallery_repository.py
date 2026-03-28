"""图库 Repository"""
from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, AuthorizationError
from app.models.gallery_image import GalleryImage


class GalleryRepository:
    """用户图库数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, image_id: str) -> GalleryImage:
        """根据 ID 获取图片"""
        result = self.db.execute(
            select(GalleryImage).where(GalleryImage.id == image_id)
        )
        image = result.scalar_one_or_none()
        if not image:
            raise NotFoundError(f"图片 ID {image_id} 不存在")
        return image

    def get_by_id_and_user(self, image_id: str, user_id: int) -> GalleryImage:
        """根据 ID 和用户ID 获取图片（校验权限）"""
        result = self.db.execute(
            select(GalleryImage).where(
                and_(
                    GalleryImage.id == image_id,
                    GalleryImage.user_id == user_id
                )
            )
        )
        image = result.scalar_one_or_none()
        if not image:
            raise NotFoundError(f"图片 ID {image_id} 不存在或无权访问")
        return image

    def create(
        self,
        user_id: int,
        url: str,
        type: str,
        task_id: str,
        dish_name: str = None,
    ) -> GalleryImage:
        """创建图片记录"""
        image = GalleryImage(
            user_id=user_id,
            url=url,
            type=type,
            task_id=task_id,
            dish_name=dish_name,
        )
        self.db.add(image)
        self.db.flush()
        self.db.refresh(image)
        return image

    def soft_delete(self, image_id: str, user_id: int) -> GalleryImage:
        """软删除图片（校验用户权限）"""
        image = self.get_by_id_and_user(image_id, user_id)
        image.deleted = True
        self.db.flush()
        return image

    def list_active(
        self, user_id: int, skip: int = 0, limit: int = 20
    ) -> tuple[list[GalleryImage], int]:
        """获取用户未删除的图片列表"""
        # 构建基础查询（只查未删除的）
        base_query = select(GalleryImage).where(
            and_(
                GalleryImage.user_id == user_id,
                GalleryImage.deleted == False
            )
        )

        # 获取总数
        count_result = self.db.execute(
            select(func.count(GalleryImage.id)).where(
                and_(
                    GalleryImage.user_id == user_id,
                    GalleryImage.deleted == False
                )
            )
        )
        total = count_result.scalar()

        # 获取列表
        result = self.db.execute(
            base_query
            .offset(skip)
            .limit(limit)
            .order_by(GalleryImage.created_at.desc())
        )
        images = list(result.scalars().all())

        return images, total

    def list_by_type(
        self, user_id: int, image_type: str, skip: int = 0, limit: int = 20
    ) -> tuple[list[GalleryImage], int]:
        """获取用户指定类型的图片列表"""
        base_query = select(GalleryImage).where(
            and_(
                GalleryImage.user_id == user_id,
                GalleryImage.deleted == False,
                GalleryImage.type == image_type
            )
        )

        # 获取总数
        count_result = self.db.execute(
            select(func.count(GalleryImage.id)).where(
                and_(
                    GalleryImage.user_id == user_id,
                    GalleryImage.deleted == False,
                    GalleryImage.type == image_type
                )
            )
        )
        total = count_result.scalar()

        # 获取列表
        result = self.db.execute(
            base_query
            .offset(skip)
            .limit(limit)
            .order_by(GalleryImage.created_at.desc())
        )
        images = list(result.scalars().all())

        return images, total
