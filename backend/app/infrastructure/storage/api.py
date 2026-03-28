"""存储 API 路由"""
import os
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Path, Query
from fastapi.responses import StreamingResponse, FileResponse

from app.infrastructure.storage.factory import get_storage
from app.infrastructure.storage.utils import (
    generate_unique_filename,
    validate_file_type,
    get_content_type_from_extension,
)
from app.infrastructure.storage.thumbnail import get_thumbnail_service

router = APIRouter(prefix="/storage", tags=["storage"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    path: Optional[str] = Query(None, description="存储路径，如 'images/dish/photo.jpg'"),
    generate_thumbnail: bool = Query(False, description="是否生成缩略图"),
    prefix: str = Query("file", description="文件名前缀"),
):
    """上传文件

    Args:
        file: 上传的文件
        path: 存储路径，默认自动生成
        generate_thumbnail: 是否生成缩略图
        prefix: 文件名前缀

    Returns:
        dict: 包含文件 URL 等信息
    """
    # 验证文件类型
    if file.content_type and not validate_file_type(file.content_type):
        raise HTTPException(status_code=400, detail=f"File type not allowed: {file.content_type}")

    # 生成存储路径
    if not path:
        ext = os.path.splitext(file.filename or "")[1] or ".bin"
        unique_filename = generate_unique_filename(file.filename or f"upload{ext}", prefix)
        path = f"uploads/{unique_filename}"
    else:
        # 如果提供了完整路径，使用原文件名
        unique_filename = generate_unique_filename(file.filename or "upload", prefix)
        path = f"{path.rstrip('/')}/{unique_filename}"

    # 读取文件内容
    content = await file.read()

    # 上传到存储
    storage = get_storage()
    url = await storage.upload(content, path, file.content_type or "application/octet-stream")

    result = {
        "success": True,
        "url": url,
        "path": path,
        "filename": unique_filename,
        "content_type": file.content_type,
        "size": len(content),
    }

    # 如果需要生成缩略图
    if generate_thumbnail and file.content_type and file.content_type.startswith("image/"):
        try:
            thumb_service = get_thumbnail_service()
            thumbnail_content, thumb_filename = thumb_service.generate_thumbnail(
                content,
                prefix=f"thumb_{prefix}",
            )
            result["thumbnail"] = {
                "filename": thumb_filename,
                "url": thumb_service.create_thumbnail_url(thumb_filename),
                "size": len(thumbnail_content),
            }
        except Exception as e:
            result["thumbnail_error"] = str(e)

    return result


@router.get("/{path:path}")
async def get_file(
    path: str = Path(..., description="文件路径"),
):
    """获取/下载文件

    Args:
        path: 文件存储路径

    Returns:
        FileResponse 或 StreamingResponse: 文件内容
    """
    storage = get_storage()

    try:
        content = await storage.download(path)
        content_type = get_content_type_from_extension(path)

        return StreamingResponse(
            iter([content]),
            media_type=content_type,
            headers={
                "Content-Disposition": f'inline; filename="{os.path.basename(path)}"',
                "Content-Length": str(len(content)),
            },
        )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{path:path}")
async def delete_file(
    path: str = Path(..., description="文件路径"),
):
    """删除文件

    Args:
        path: 文件存储路径

    Returns:
        dict: 删除结果
    """
    storage = get_storage()
    success = await storage.delete(path)

    if success:
        return {"success": True, "message": "File deleted", "path": path}
    else:
        raise HTTPException(status_code=404, detail="File not found or could not be deleted")


@router.get("/{path:path}/info")
async def get_file_info(
    path: str = Path(..., description="文件路径"),
):
    """获取文件信息

    Args:
        path: 文件存储路径

    Returns:
        dict: 文件信息
    """
    storage = get_storage()

    try:
        content = await storage.download(path)
        return {
            "success": True,
            "path": path,
            "url": storage.get_url(path),
            "size": len(content),
            "content_type": get_content_type_from_extension(path),
        }
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
