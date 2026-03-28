"""图库 API"""
from fastapi import APIRouter, Depends, File, UploadFile, Query, Form
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.schemas.library import (
    ImageResponse,
    ImageListResponse,
    ImageUploadResponse,
    ImageUpdate,
    GenerateTagsResponse,
    VectorizeResponse,
)
from app.services.library_service import LibraryService


router = APIRouter(prefix="/library", tags=["图库管理"])


@router.post("/images", response_model=ImageUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """上传图片到图库（需管理员权限）

    上传图片后会创建记录，初始状态为 pending_tags（待生成标签）。
    """
    service = LibraryService(db)

    # 读取文件内容
    content = await file.read()

    return await service.upload_image(
        file_content=content,
        filename=file.filename or "image.jpg",
        content_type=file.content_type or "image/jpeg",
    )


@router.get("/images", response_model=ImageListResponse)
async def list_images(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取图库图片列表（需管理员权限）"""
    service = LibraryService(db)
    return await service.list_images(page=page, page_size=page_size)


@router.get("/images/{image_id}", response_model=ImageResponse)
async def get_image(
    image_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取图片详情（需管理员权限）"""
    service = LibraryService(db)
    return await service.get_image(image_id)


@router.put("/images/{image_id}", response_model=ImageResponse)
async def update_image_tags(
    image_id: str,
    image_data: ImageUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """更新图片标签（需管理员权限）

    管理员可以手动添加、修改、删除图片标签。
    """
    service = LibraryService(db)

    if image_data.tags is not None:
        return await service.update_image_tags(image_id, image_data.tags)

    return await service.get_image(image_id)


@router.delete("/images/{image_id}")
async def delete_image(
    image_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """删除图片（需管理员权限）

    删除图片会同时删除 OSS 上的文件和 Qdrant 中的向量。
    """
    service = LibraryService(db)
    await service.delete_image(image_id)
    return {"message": "图片已删除"}


@router.post("/images/{image_id}/generate-tags", response_model=GenerateTagsResponse)
async def generate_tags(
    image_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """生成图片标签（需管理员权限）

    调用图像识别模型（qwen-vl-plus）分析图片内容，生成 3-5 个关键词标签。
    生成标签后，图片状态会变为 pending_vector（待向量化）。
    """
    service = LibraryService(db)
    return await service.generate_tags(image_id)


@router.post("/images/{image_id}/vectorize", response_model=VectorizeResponse)
async def vectorize_tags(
    image_id: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """向量化图片标签（需管理员权限）

    将图片标签通过文本嵌入模型向量化，存入向量数据库（Qdrant）。
    向量化完成后，图片状态会变为 ready（完成）。
    """
    service = LibraryService(db)
    return await service.vectorize_tags(image_id)