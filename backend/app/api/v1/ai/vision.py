"""视觉模型 API 路由"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer

from app.schemas.vision import (
    ImageGenerateRequest,
    ImageGenerateResponse,
    ImageUnderstandRequest,
    ImageUnderstandResponse,
    ImageEnhanceRequest,
    ImageEnhanceResponse,
    ImageEnhanceResultResponse,
    VisionErrorResponse,
)
from app.services.vision_service import vision_service
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter(prefix="/vision", tags=["视觉模型"])

# 依赖
security = HTTPBearer()


@router.post(
    "/image/generate",
    response_model=ImageGenerateResponse,
    responses={
        400: {"model": VisionErrorResponse},
        401: {"model": VisionErrorResponse},
        500: {"model": VisionErrorResponse},
    },
    summary="图片生成",
    description="使用火山方舟模型生成图片，支持文生图和图生图",
)
async def generate_image(
    request: ImageGenerateRequest,
    user: User = Depends(get_current_user),
):
    """
    生成图片

    - **model**: 模型名称，默认 doubao-seedream-5-0-lite
    - **prompt**: 图片描述/提示词
    - **size**: 图片尺寸，如 2048x2048
    - **image**: 参考图URL（图生图时使用）
    - **watermark**: 是否添加水印
    - **guidance_scale**: 提示词权重 (1-10)
    """
    try:
        return await vision_service.generate_image(request)
    except NotImplementedError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"图片生成失败: {str(e)}",
        )


@router.post(
    "/image/understand",
    response_model=ImageUnderstandResponse,
    responses={
        400: {"model": VisionErrorResponse},
        401: {"model": VisionErrorResponse},
        500: {"model": VisionErrorResponse},
    },
    summary="图片理解/问答",
    description="使用阿里百炼模型理解图片内容并回答问题",
)
async def understand_image(
    request: ImageUnderstandRequest,
    user: User = Depends(get_current_user),
):
    """
    理解图片

    - **model**: 模型名称，默认 qwen-vl-plus
    - **image_url**: 图片URL
    - **question**: 问题/指令
    """
    try:
        return await vision_service.understand_image(request)
    except NotImplementedError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"图片理解失败: {str(e)}",
        )


@router.post(
    "/image/enhance",
    response_model=ImageEnhanceResponse,
    responses={
        400: {"model": VisionErrorResponse},
        401: {"model": VisionErrorResponse},
        500: {"model": VisionErrorResponse},
    },
    summary="图像超分",
    description="使用火山引擎veImageX模型对图片进行超分辨率处理",
)
async def enhance_image(
    request: ImageEnhanceRequest,
    user: User = Depends(get_current_user),
):
    """
    提交图像超分任务

    - **image_url**: 待处理图片URL
    - **resolution**: 输出分辨率，可选 4k 或 8k
    """
    try:
        return await vision_service.enhance_image(request)
    except NotImplementedError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"图像超分提交失败: {str(e)}",
        )


@router.get(
    "/image/enhance/{task_id}",
    response_model=ImageEnhanceResultResponse,
    responses={
        404: {"model": VisionErrorResponse},
        500: {"model": VisionErrorResponse},
    },
    summary="查询超分任务结果",
    description="查询图像超分任务的状态和结果",
)
async def get_enhance_result(
    task_id: str,
    user: User = Depends(get_current_user),
):
    """
    查询超分任务结果

    - **task_id**: 任务ID
    """
    try:
        return await vision_service.get_enhance_result(task_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}",
        )


@router.get(
    "/image/task/{task_id}",
    responses={
        404: {"model": VisionErrorResponse},
        500: {"model": VisionErrorResponse},
    },
    summary="查询任务状态",
    description="查询图片生成或超分任务的状态",
)
async def get_task_status(
    task_id: str,
    provider: str = "volc_ark",
    user: User = Depends(get_current_user),
):
    """
    查询任务状态

    - **task_id**: 任务ID
    - **provider**: 供应商 (volc_ark 或 volc_imagex)
    """
    try:
        result = await vision_service.get_task_status(task_id, provider)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}",
        )