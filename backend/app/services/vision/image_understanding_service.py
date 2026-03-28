"""图片理解服务

负责调用 DashScope VL 模型理解图片内容
"""

import logging
from typing import Optional

from app.adapters.vision.factory import vision_factory
from app.schemas.vision import (
    ImageUnderstandRequest,
    ImageUnderstandResponse,
    UsageSchema,
)

logger = logging.getLogger(__name__)


class ImageUnderstandingService:
    """图片理解服务"""

    def __init__(self):
        pass

    async def understand_image(
        self,
        image_url: str,
        question: str,
        model: str = "qwen-vl-plus",
    ) -> ImageUnderstandResponse:
        """
        理解图片

        Args:
            image_url: 图片 URL
            question: 问题/指令
            model: 模型名称，默认 qwen-vl-plus

        Returns:
            ImageUnderstandResponse: 图片理解响应
        """
        adapter = vision_factory.get_image_understander()

        result = await adapter.understand_image(
            image_url=image_url,
            question=question,
            model=model,
        )

        return ImageUnderstandResponse(
            answer=result.get("answer", ""),
            usage=UsageSchema(**result.get("usage", {})),
        )