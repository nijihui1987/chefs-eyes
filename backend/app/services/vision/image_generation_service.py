"""图片生成服务

负责调用 Volc Ark 模型生成图片
"""

import logging
from typing import Any, Dict, Optional

from app.adapters.vision.factory import vision_factory
from app.core.config import settings
from app.schemas.vision import (
    ImageGenerateRequest,
    ImageGenerateResponse,
    ImageResultSchema,
)

logger = logging.getLogger(__name__)


class ImageGenerationService:
    """图片生成服务"""

    def __init__(self):
        pass

    async def generate_image(self, request: ImageGenerateRequest) -> ImageGenerateResponse:
        """
        生成图片

        Args:
            request: 图片生成请求

        Returns:
            ImageGenerateResponse: 图片生成响应
        """
        adapter = vision_factory.get_image_generator()

        result = await adapter.generate_image(
            prompt=request.prompt,
            model=request.model or settings.VOLC_IMAGE_MODEL,
            size=request.size,
            image=request.image,
            watermark=request.watermark,
            response_format=request.response_format,
            guidance_scale=request.guidance_scale,
        )

        return ImageGenerateResponse(
            task_id=result.get("task_id", ""),
            status=result.get("status", "completed"),
            images=[ImageResultSchema(**img) for img in result.get("images", [])],
        )

    async def get_task_status(self, task_id: str, provider: str = "volc_ark") -> Dict[str, Any]:
        """
        查询任务状态

        Args:
            task_id: 任务ID
            provider: 供应商 (volc_ark, volc_imagex)

        Returns:
            包含 status 的字典
        """
        adapter = vision_factory.get_adapter(provider)
        if not adapter:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": f"未知的供应商: {provider}",
            }

        return await adapter.get_task_status(task_id)