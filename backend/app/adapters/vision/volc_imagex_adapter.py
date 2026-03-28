"""火山引擎veImageX超分适配器"""

import asyncio
import hashlib
import hmac
import time
import base64
import logging
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings
from app.services.oss_service import get_oss_instance
from app.services.thumbnail_service import thumbnail_service
from .base import VisionAdapter, ImageResult


class VolcImageXAdapter(VisionAdapter):
    """火山引擎veImageX图像超分适配器"""

    def __init__(self):
        self.service_id = settings.VOLC_IMAGEX_SERVICE_ID
        self.endpoint = settings.VOLC_IMAGEX_ENDPOINT or "https://visual.volcengineapi.com"
        self.api_key = settings.VOLC_ARK_API_KEY  # 超分使用相同的API Key

    @property
    def provider(self) -> str:
        return "volc_imagex"

    async def generate_image(
        self,
        prompt: str,
        model: str,
        size: Optional[str] = None,
        image: Optional[str] = None,
        watermark: Optional[bool] = True,
        **kwargs
    ) -> Dict[str, Any]:
        """veImageX不支持图片生成"""
        raise NotImplementedError("veImageX不支持图片生成，请使用方舟适配器")

    async def understand_image(
        self,
        image_url: str,
        question: str,
        model: str = "qwen-vl-plus",
        **kwargs
    ) -> Dict[str, Any]:
        """veImageX不支持图片理解"""
        raise NotImplementedError("veImageX不支持图片理解，请使用百炼适配器")

    async def enhance_image(
        self,
        image_url: str,
        resolution: str = "4k",
        **kwargs
    ) -> Dict[str, Any]:
        """
        提交图像超分任务

        Args:
            image_url: 待处理图片URL
            resolution: 输出分辨率 (4k 或 8k)

        Returns:
            包含 task_id, status 的字典
        """
        # 确定超分倍数
        scale = 4 if resolution == "4k" else 8

        # 构建请求
        request_body = {
            "image_url": image_url,
            "scale": scale,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.endpoint}/api/v1/image/super_resolution",
                    headers=headers,
                    json=request_body,
                )
                response.raise_for_status()
                result = response.json()

                task_id = result.get("task_id", "")
                return {
                    "task_id": task_id,
                    "status": "pending",
                }

        except httpx.HTTPStatusError as e:
            error_detail = e.response.text
            raise Exception(f"veImageX API错误: {e.response.status_code} - {error_detail}")
        except Exception as e:
            raise Exception(f"veImageX API调用失败: {str(e)}")

    async def get_enhance_result(self, task_id: str) -> Dict[str, Any]:
        """
        查询超分任务结果

        Args:
            task_id: 任务ID

        Returns:
            包含 task_id, status, image 的字典
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.endpoint}/api/v1/image/super_resolution/{task_id}",
                    headers=headers,
                )
                response.raise_for_status()
                result = response.json()

                status = result.get("status", "unknown")

                if status == "done":
                    image_data = result.get("data", {})
                    image_url = image_data.get("url", "")

                    # 下载结果并上传到OSS
                    if image_url:
                        try:
                            async with httpx.AsyncClient(timeout=60.0) as client:
                                resp = await client.get(image_url)
                                resp.raise_for_status()
                                image_bytes = resp.content

                                # 上传到OSS
                                oss = get_oss_instance()
                                if oss:
                                    oss_url = oss.upload_image_bytes(
                                        image_bytes,
                                        f"enhanced/{task_id}.jpg"
                                    )
                                else:
                                    oss_url = image_url

                                # 生成缩略图
                                thumbnail_url = await thumbnail_service.generate_thumbnail(oss_url)

                                return {
                                    "task_id": task_id,
                                    "status": status,
                                    "image": ImageResult(
                                        url=oss_url,
                                        thumbnail_url=thumbnail_url,
                                        width=image_data.get("width", 0),
                                        height=image_data.get("height", 0),
                                    ).model_dump(),
                                }
                        except Exception as e:
                            # 如果下载失败，返回原始URL
                            logging.warning(f"超分结果下载失败: task_id={task_id}, url={image_url}, 错误: {str(e)}")
                            return {
                                "task_id": task_id,
                                "status": status,
                                "image": ImageResult(
                                    url=image_url,
                                    thumbnail_url=image_url,
                                    width=image_data.get("width", 0),
                                    height=image_data.get("height", 0),
                                ).model_dump(),
                            }

                    return {
                        "task_id": task_id,
                        "status": status,
                        "image": None,
                    }

                return {
                    "task_id": task_id,
                    "status": status,
                    "image": None,
                }

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return {
                    "task_id": task_id,
                    "status": "not_found",
                    "error": "任务不存在或已过期",
                }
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

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """查询任务状态"""
        result = await self.get_enhance_result(task_id)
        return {
            "task_id": task_id,
            "status": result.get("status", "unknown"),
        }