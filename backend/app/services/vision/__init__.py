"""视觉模型服务模块

拆分后的服务结构：
- image_generation_service: 图片生成（Volc Ark）
- image_understanding_service: 图片理解（DashScope VL）
- image_enhancement_service: 图片增强（Volc veImageX）
"""

from app.services.vision.image_generation_service import ImageGenerationService
from app.services.vision.image_understanding_service import ImageUnderstandingService
from app.services.vision.image_enhancement_service import ImageEnhancementService

# 全局单例实例（保持向后兼容）
image_generation_service = ImageGenerationService()
image_understanding_service = ImageUnderstandingService()
image_enhancement_service = ImageEnhancementService()

__all__ = [
    "ImageGenerationService",
    "ImageUnderstandingService",
    "ImageEnhancementService",
    "image_generation_service",
    "image_understanding_service",
    "image_enhancement_service",
]