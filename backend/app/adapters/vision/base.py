"""视觉模型适配器基类"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from pydantic import BaseModel


class ImageResult(BaseModel):
    """图片结果"""
    url: str
    thumbnail_url: Optional[str] = None
    width: int = 0
    height: int = 0


class VisionAdapter(ABC):
    """视觉模型适配器基类"""

    @property
    @abstractmethod
    def provider(self) -> str:
        """供应商名称"""
        pass

    @abstractmethod
    async def generate_image(
        self,
        prompt: str,
        model: str,
        size: Optional[str] = None,
        image: Optional[str] = None,
        watermark: Optional[bool] = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        生成图片

        Args:
            prompt: 图片描述
            model: 模型名称
            size: 图片尺寸
            image: 参考图URL
            watermark: 是否添加水印
            **kwargs: 其他参数

        Returns:
            包含 task_id, status, images 的字典
        """
        pass

    @abstractmethod
    async def understand_image(
        self,
        image_url: str,
        question: str,
        model: str = "qwen-vl-plus",
        **kwargs
    ) -> Dict[str, Any]:
        """
        理解图片

        Args:
            image_url: 图片URL
            question: 问题
            model: 模型名称
            **kwargs: 其他参数

        Returns:
            包含 answer, usage 的字典
        """
        pass

    @abstractmethod
    async def enhance_image(
        self,
        image_url: str,
        resolution: str = "4k",
        **kwargs
    ) -> Dict[str, Any]:
        """
        超分图片

        Args:
            image_url: 图片URL
            resolution: 分辨率 (4k, 8k)
            **kwargs: 其他参数

        Returns:
            包含 task_id, status 的字典
        """
        pass

    @abstractmethod
    async def get_enhance_result(self, task_id: str) -> Dict[str, Any]:
        """
        查询超分任务结果

        Args:
            task_id: 任务ID

        Returns:
            包含 task_id, status, image 的字典
        """
        pass

    @abstractmethod
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        查询任务状态

        Args:
            task_id: 任务ID

        Returns:
            包含 status 的字典
        """
        pass