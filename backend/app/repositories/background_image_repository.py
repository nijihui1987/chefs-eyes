"""背景图 Repository"""
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.background_image import BackgroundImage, VectorStatus


class BackgroundImageRepository:
    """背景图数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, bg_image: BackgroundImage) -> BackgroundImage:
        """创建背景图记录"""
        self.db.add(bg_image)
        self.db.flush()
        self.db.refresh(bg_image)
        return bg_image

    def get_by_id(self, bg_id: str) -> BackgroundImage | None:
        """根据 ID 获取背景图"""
        return self.db.query(BackgroundImage).filter(
            BackgroundImage.id == bg_id
        ).first()

    def get_list(
        self,
        skip: int = 0,
        limit: int = 20,
        vector_status: str | None = None,
    ) -> tuple[Sequence[BackgroundImage], int]:
        """获取背景图列表

        Args:
            skip: 跳过数量
            limit: 返回数量
            vector_status: 向量状态过滤

        Returns:
            tuple: (背景图列表, 总数)
        """
        query = self.db.query(BackgroundImage)

        if vector_status:
            query = query.filter(BackgroundImage.vector_status == vector_status)

        total = query.count()
        items = query.order_by(BackgroundImage.created_at.desc()).offset(skip).limit(limit).all()

        return items, total

    def update_vector_status(
        self,
        bg_id: str,
        vector_id: str,
        status: str = VectorStatus.COMPLETED,
    ) -> BackgroundImage | None:
        """更新向量状态

        Args:
            bg_id: 背景图 ID
            vector_id: Qdrant 向量 ID
            status: 向量状态

        Returns:
            BackgroundImage | None: 更新后的背景图
        """
        bg_image = self.get_by_id(bg_id)
        if bg_image:
            bg_image.vector_id = vector_id
            bg_image.vector_status = status
            self.db.flush()
            self.db.refresh(bg_image)
        return bg_image

    def delete(self, bg_id: str) -> bool:
        """删除背景图

        Args:
            bg_id: 背景图 ID

        Returns:
            bool: 是否删除成功
        """
        bg_image = self.get_by_id(bg_id)
        if bg_image:
            self.db.delete(bg_image)
            self.db.flush()
            return True
        return False

    def bulk_create(self, bg_images: list[BackgroundImage]) -> list[BackgroundImage]:
        """批量创建背景图

        Args:
            bg_images: 背景图列表

        Returns:
            list[BackgroundImage]: 创建的背景图列表
        """
        self.db.add_all(bg_images)
        self.db.flush()
        return bg_images
