"""图片增强服务

负责调用 Volc veImageX 模型进行图片超分辨率处理
"""

import logging
from typing import Any, Dict

from app.adapters.vision.factory import vision_factory
from app.schemas.vision import (
    ImageEnhanceRequest,
    ImageEnhanceResponse,
    ImageEnhanceResultResponse,
    ImageResultSchema,
)

logger = logging.getLogger(__name__)


class ImageEnhancementService:
    """图片增强服务"""

    def __init__(self):
        pass

    async def enhance_image(self, request: ImageEnhanceRequest) -> ImageEnhanceResponse:
        """
        提交图像超分任务

        Args:
            request: 图像超分请求

        Returns:
            ImageEnhanceResponse: 超分响应
        """
        adapter = vision_factory.get_image_enhancer()

        result = await adapter.enhance_image(
            image_url=request.image_url,
            resolution=request.resolution or "4k",
        )

        return ImageEnhanceResponse(
            task_id=result.get("task_id", ""),
            status=result.get("status", "pending"),
        )

    async def get_enhance_result(self, task_id: str) -> ImageEnhanceResultResponse:
        """
        查询超分任务结果

        Args:
            task_id: 任务ID

        Returns:
            ImageEnhanceResultResponse: 超分结果响应
        """
        adapter = vision_factory.get_image_enhancer()

        result = await adapter.get_enhance_result(task_id)

        image_data = result.get("image")
        image = None
        if image_data:
            image = ImageResultSchema(**image_data)

        return ImageEnhanceResultResponse(
            task_id=result.get("task_id", task_id),
            status=result.get("status", "unknown"),
            image=image,
        )