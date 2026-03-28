"""阿里百炼视觉理解适配器"""

from typing import Any, Dict, Optional

import httpx

from app.core.config import settings
from .base import VisionAdapter, ImageResult


class DashScopeVLAdapter(VisionAdapter):
    """阿里百炼视觉理解适配器"""

    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY 未配置，请在 .env 中设置")
        self.endpoint = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.default_model = "qwen-vl-plus"

    @property
    def provider(self) -> str:
        return "dashscope_vl"

    async def generate_image(
        self,
        prompt: str,
        model: str,
        size: Optional[str] = None,
        image: Optional[str] = None,
        watermark: Optional[bool] = True,
        **kwargs
    ) -> Dict[str, Any]:
        """百炼不支持图片生成"""
        raise NotImplementedError("百炼不支持图片生成，请使用方舟适配器")

    async def understand_image(
        self,
        image_url: str,
        question: str,
        model: str = "qwen-vl-plus",
        **kwargs
    ) -> Dict[str, Any]:
        """
        调用百炼视觉理解API

        Args:
            image_url: 图片URL
            question: 问题/指令
            model: 模型名称

        Returns:
            包含 answer, usage 的字典
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        request_body = {
            "model": model or self.default_model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            }
                        },
                        {
                            "type": "text",
                            "text": question
                        }
                    ]
                }
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.endpoint}/chat/completions",
                    headers=headers,
                    json=request_body,
                )
                response.raise_for_status()
                result = response.json()

                # 解析响应
                choices = result.get("choices", [])
                if choices:
                    message = choices[0].get("message", {})
                    answer = message.get("content", "")
                else:
                    answer = ""

                usage = result.get("usage", {})

                return {
                    "answer": answer,
                    "usage": {
                        "prompt_tokens": usage.get("prompt_tokens", 0),
                        "completion_tokens": usage.get("completion_tokens", 0),
                        "total_tokens": usage.get("total_tokens", 0),
                    }
                }

        except httpx.HTTPStatusError as e:
            error_detail = e.response.text
            raise Exception(f"百炼API错误: {e.response.status_code} - {error_detail}")
        except Exception as e:
            raise Exception(f"百炼API调用失败: {str(e)}")

    async def enhance_image(
        self,
        image_url: str,
        resolution: str = "4k",
        **kwargs
    ) -> Dict[str, Any]:
        """百炼不支持图片超分"""
        raise NotImplementedError("百炼不支持图片超分，请使用veImageX适配器")

    async def get_enhance_result(self, task_id: str) -> Dict[str, Any]:
        """百炼不支持图片超分"""
        raise NotImplementedError("百炼不支持图片超分")

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """百炼视觉理解是同步的，无需查询状态"""
        return {
            "task_id": task_id,
            "status": "completed",
        }