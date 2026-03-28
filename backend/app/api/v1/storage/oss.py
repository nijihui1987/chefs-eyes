"""OSS API"""
import asyncio
import re
import time
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException

from app.core.security import get_current_user
from app.models.user import User
from app.schemas.oss import OSSUploadResponse
from app.services.storage_service import get_storage_service


router = APIRouter(prefix="/oss", tags=["OSS 存储"])

# 允许的文件夹白名单
ALLOWED_FOLDERS = {
    "uploads",
    "generated",
    "thumbnails",
    "library",
    "masterpiece",
    "masterpiece/originals",
    "masterpiece/generated",
    "masterpiece/backgrounds",
    "backgrounds",
    "ads",
}

# 允许的图片扩展名白名单
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}

# 最大文件大小（10MB）
MAX_FILE_SIZE = 10 * 1024 * 1024


def validate_folder(folder: str) -> str:
    """验证文件夹名称白名单

    Args:
        folder: 文件夹名称

    Returns:
        str: 验证通过的文件夹名称

    Raises:
        HTTPException: 当文件夹名称不在白名单中时
    """
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid folder '{folder}'. Allowed: {', '.join(sorted(ALLOWED_FOLDERS))}"
        )
    return folder


def validate_filename(filename: str) -> str:
    """验证并清理文件名

    Args:
        filename: 原始文件名

    Returns:
        str: 清理后的文件名

    Raises:
        HTTPException: 当文件扩展名不在白名单中时
    """
    if not filename:
        raise HTTPException(status_code=400, detail="Filename cannot be empty")

    # 提取扩展名并转为小写
    ext_match = re.search(r'\.([a-zA-Z0-9]+)$', filename)
    if not ext_match:
        raise HTTPException(status_code=400, detail="File must have an extension")

    ext = "." + ext_match.group(1).lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File extension '{ext}' not allowed. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    return filename


@router.post("/upload", response_model=OSSUploadResponse)
async def upload_file(
    folder: str = Form(default="uploads"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """上传文件到存储（支持 OSS 和本地存储）

    Args:
        folder: 存储文件夹 (uploads, generated, thumbnails, library, masterpiece, etc.)
        file: 上传的文件
        current_user: 当前登录用户

    Returns:
        OSSUploadResponse: 包含 URL 和存储路径
    """
    # 验证 folder 白名单
    folder = validate_folder(folder)

    # 验证文件名扩展名
    original_filename = validate_filename(file.filename)

    # 生成文件名: {timestamp}_{uuid}_{original_filename}
    timestamp = int(time.time())
    unique_id = uuid.uuid4().hex[:8]
    filename = f"{timestamp}_{unique_id}_{original_filename}"

    # 构建存储路径: {folder}/{user_id}/{filename}
    object_key = f"{folder}/{current_user.id}/{filename}"

    # 读取文件内容
    content = await file.read()

    # 检查文件大小
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"文件过大，最大支持 {MAX_FILE_SIZE // (1024 * 1024)}MB"
        )

    # 获取统一存储服务并上传
    storage_service = get_storage_service()
    result = await asyncio.to_thread(
        storage_service.upload_data,
        object_key=object_key,
        data=content,
        content_type=file.content_type,
    )

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=f"文件上传失败: {result.get('error', 'Unknown error')}")

    return OSSUploadResponse(
        url=result["url"],
        path=object_key,
    )