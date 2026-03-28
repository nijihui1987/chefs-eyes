"""火山引擎方舟图片生成适配器"""

import asyncio
import base64
import json
import logging
from typing import Any, Dict, Optional
from urllib.parse import urlparse

from app.core.config import settings
from app.services.oss_service import get_oss_instance
from app.services.thumbnail_service import thumbnail_service
from .base import VisionAdapter, ImageResult


logger = logging.getLogger(__name__)


class VolcArkAdapter(VisionAdapter):
    """火山引擎方舟图片生成适配器"""

    def __init__(self):
        self.api_key = settings.VOLC_ARK_API_KEY
        self.endpoint = settings.VOLC_ARK_ENDPOINT or "https://ark.cn-beijing.volces.com/api/v3"
        self.default_model = settings.VOLC_IMAGE_MODEL or "doubao-seedream-5-0-260128"

    @property
    def provider(self) -> str:
        return "volc_ark"

    async def generate_image(
        self,
        prompt: str,
        model: str,
        size: Optional[str] = None,
        image: Optional[str | list[str]] = None,
        watermark: Optional[bool] = True,
        response_format: str = "url",
        **kwargs
    ) -> Dict[str, Any]:
        """
        调用方舟图片生成API

        Args:
            prompt: 图片描述
            model: 模型名称
            size: 图片尺寸 (如 2048x2048)
            image: 参考图URL或URL列表（支持多参考图，最多14张）
            watermark: 是否添加水印
            response_format: 返回格式 (url 或 b64_json)
            **kwargs: 其他参数 (如 guidance_scale)

        Returns:
            包含 task_id, status, images 的字典
        """
        import httpx

        # 处理参考图（支持单张或数组）
        image_data = None
        if image:
            if isinstance(image, list):
                # 多参考图：下载并转换每个图片
                image_data = []
                for idx, img in enumerate(image):
                    if img.startswith("data:"):
                        image_data.append(img)
                    else:
                        # URL 图片，需要下载并转换
                        try:
                            logger.info(f"[方舟API] 下载参考图 {idx}: {img[:100]}...")
                            async with httpx.AsyncClient(timeout=30.0) as client:
                                response = await client.get(img)
                                logger.info(f"[方舟API] 参考图 {idx} 下载完成, size={len(response.content)}")
                                image_data.append(f"data:image/png;base64,{base64.b64encode(response.content).decode()}")
                        except Exception as e:
                            logger.error(f"[方舟API] 参考图下载失败 {idx}: {img[:100]}, 错误: {str(e)}")
                            # 下载失败时使用空字符串占位
                            image_data.append("")
            elif image.startswith("data:"):
                # 单张 Base64 图片
                image_data = image
            else:
                # 单张 URL 图片，需要下载并转换
                try:
                    logger.info(f"[方舟API] 下载参考图: {image[:100]}...")
                    async with httpx.AsyncClient(timeout=30.0) as client:
                        response = await client.get(image)
                        logger.info(f"[方舟API] 参考图下载完成, size={len(response.content)}")
                        image_data = f"data:image/png;base64,{base64.b64encode(response.content).decode()}"
                except Exception as e:
                    logger.error(f"[方舟API] 参考图下载失败: {image[:100]}, 错误: {str(e)}")

        # 构建请求
        request_body = {
            "model": model or self.default_model,
            "prompt": prompt,
            "watermark": watermark if watermark is not None else True,
            "response_format": response_format,
        }

        if size:
            request_body["size"] = size

        if image_data:
            request_body["image"] = image_data

        # 注意：doubao-seedream-5-0-260128 模型不支持 guidance_scale 参数
        # 因此默认不传递该参数，避免 400 错误

        # 调用API
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            has_image = "image" in request_body
            logger.info(f"[方舟API] 开始调用 API, endpoint={self.endpoint}, model={model}, has_image={has_image}")
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.endpoint}/images/generations",
                    headers=headers,
                    json=request_body,
                )
                logger.info(f"[方舟API] 响应状态码: {response.status_code}")
                response.raise_for_status()
                result = response.json()
                logger.info(f"[方舟API] 响应结果: {result}")

                # 处理返回结果
                task_id = result.get("id", "")
                status = result.get("status", "completed")

                images = []
                if "data" in result and len(result["data"]) > 0:
                    for img_data in result["data"]:
                        url = img_data.get("url", "")
                        b64_json = img_data.get("b64_json", "")

                        # 如果返回的是base64，下载并上传到OSS
                        if b64_json:
                            image_bytes = base64.b64decode(b64_json)
                            # 上传到OSS
                            oss = get_oss_instance()
                            if oss:
                                url = oss.upload_image_bytes(
                                    image_bytes,
                                    f"vision/{task_id}_{len(images)}.png"
                                )

                        # 生成缩略图
                        thumbnail_url = await thumbnail_service.generate_thumbnail(url)

                        images.append(ImageResult(
                            url=url,
                            thumbnail_url=thumbnail_url,
                            width=img_data.get("width", 0),
                            height=img_data.get("height", 0),
                        ))

                return {
                    "task_id": task_id,
                    "status": status,
                    "images": [img.model_dump() for img in images],
                }

        except httpx.HTTPStatusError as e:
            error_detail = e.response.text
            logger.error(f"[方舟API] HTTP错误: {e.response.status_code}, detail: {error_detail[:500]}")
            raise Exception(f"方舟API错误: {e.response.status_code} - {error_detail}")
        except Exception as e:
            logger.error(f"[方舟API] 未知错误: {str(e)}")
            raise Exception(f"方舟API调用失败: {str(e)}")

    async def understand_image(
        self,
        image_url: str,
        question: str,
        model: str = "qwen-vl-plus",
        **kwargs
    ) -> Dict[str, Any]:
        """方舟不支持图片理解，抛出异常"""
        raise NotImplementedError("方舟不支持图片理解，请使用百炼适配器")

    async def enhance_image(
        self,
        image_url: str,
        resolution: str = "4k",
        **kwargs
    ) -> Dict[str, Any]:
        """方舟不支持图片超分，抛出异常"""
        raise NotImplementedError("方舟不支持图片超分，请使用veImageX适配器")

    async def get_enhance_result(self, task_id: str) -> Dict[str, Any]:
        """方舟不支持图片超分"""
        raise NotImplementedError("方舟不支持图片超分")

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        查询方舟任务状态

        Args:
            task_id: 任务ID

        Returns:
            包含 status 的字典
        """
        import httpx

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.endpoint}/images/generations/{task_id}",
                    headers=headers,
                )
                response.raise_for_status()
                result = response.json()

                return {
                    "task_id": task_id,
                    "status": result.get("status", "unknown"),
                }

        except httpx.HTTPStatusError as e:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": f"API错误: {e.response.status_code}",
            }
        except Exception as e:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(e),
            }