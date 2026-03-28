"""视觉模型适配器工厂"""

from typing import Dict, Optional

from .base import VisionAdapter
from .volc_ark_adapter import VolcArkAdapter
from .volc_imagex_adapter import VolcImageXAdapter
from .dashscope_vl_adapter import DashScopeVLAdapter


class VisionFactory:
    """视觉模型适配器工厂"""

    _adapters: Dict[str, VisionAdapter] = {}

    @classmethod
    def get_adapter(cls, provider: str) -> Optional[VisionAdapter]:
        """
        获取指定供应商的适配器

        Args:
            provider: 供应商名称
                - volc_ark: 火山方舟 (图片生成)
                - volc_imagex: 火山veImageX (图像超分)
                - dashscope_vl: 阿里百炼 (图片理解)

        Returns:
            VisionAdapter实例，如果供应商不支持则返回None
        """
        if provider in cls._adapters:
            return cls._adapters[provider]

        # 创建新实例
        adapter: Optional[VisionAdapter] = None

        if provider == "volc_ark":
            adapter = VolcArkAdapter()
        elif provider == "volc_imagex":
            adapter = VolcImageXAdapter()
        elif provider == "dashscope_vl":
            adapter = DashScopeVLAdapter()

        if adapter:
            cls._adapters[provider] = adapter

        return adapter

    @classmethod
    def get_image_generator(cls) -> VisionAdapter:
        """获取图片生成器适配器"""
        adapter = cls.get_adapter("volc_ark")
        if not adapter:
            raise ValueError("图片生成适配器未配置")
        return adapter

    @classmethod
    def get_image_understander(cls) -> VisionAdapter:
        """获取图片理解适配器"""
        adapter = cls.get_adapter("dashscope_vl")
        if not adapter:
            raise ValueError("图片理解适配器未配置")
        return adapter

    @classmethod
    def get_image_enhancer(cls) -> VisionAdapter:
        """获取图像超分适配器"""
        adapter = cls.get_adapter("volc_imagex")
        if not adapter:
            raise ValueError("图像超分适配器未配置")
        return adapter

    @classmethod
    def clear_cache(cls):
        """清除适配器缓存"""
        cls._adapters.clear()


# 全局单例
vision_factory = VisionFactory()