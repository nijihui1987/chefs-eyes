"""用户图库 API"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.gallery import GalleryResponse, DeleteResponse, GalleryImageItem
from app.repositories.gallery_repository import GalleryRepository


router = APIRouter(prefix="/gallery", tags=["用户图库"])


@router.get("/images", response_model=GalleryResponse)
async def get_gallery_images(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    username: str = Query(None, description="按用户名筛选（可选）"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取图库图片列表

    返回 original_images（原始图）和 generated_images（生成图）两个列表。
    只返回未删除的图片。
    如果提供了 username 参数，则返回该用户的图片；否则返回当前用户的图片。
    """
    repo = GalleryRepository(db)
    skip = (page - 1) * page_size

    # 确定查询的用户ID
    query_user_id = user.id
    if username:
        # 通过用户名查找对应用户
        result = db.execute(select(User).where(User.username == username))
        target_user = result.scalar_one_or_none()
        if target_user:
            query_user_id = target_user.id
        else:
            # 用户不存在时返回空结果
            return GalleryResponse(
                original_images=[],
                generated_images=[],
                total=0,
                page=page,
                page_size=page_size
            )

    # 获取原始图
    original_images, original_total = repo.list_by_type(
        user_id=query_user_id,
        image_type="original",
        skip=skip,
        limit=page_size
    )

    # 获取生成图
    generated_images, generated_total = repo.list_by_type(
        user_id=query_user_id,
        image_type="generated",
        skip=skip,
        limit=page_size
    )

    return GalleryResponse(
        original_images=[
            GalleryImageItem(
                id=img.id,
                url=img.url,
                type=img.type,
                task_id=img.task_id,
                dish_name=img.dish_name,
                created_at=img.created_at
            ) for img in original_images
        ],
        generated_images=[
            GalleryImageItem(
                id=img.id,
                url=img.url,
                type=img.type,
                task_id=img.task_id,
                dish_name=img.dish_name,
                created_at=img.created_at
            ) for img in generated_images
        ],
        total=original_total + generated_total,
        page=page,
        page_size=page_size
    )


@router.delete("/images/{image_id}", response_model=DeleteResponse)
async def delete_gallery_image(
    image_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除图库图片（软删除）

    只能删除属于当前用户的图片。
    """
    repo = GalleryRepository(db)
    repo.soft_delete(image_id, user.id)
    return DeleteResponse(success=True, message="删除成功")