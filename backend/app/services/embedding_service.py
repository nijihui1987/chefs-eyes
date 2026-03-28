"""Embedding 服务 - 调用阿里百炼 text-embedding-v2 API 将文本转为向量"""
from __future__ import annotations

import httpx
from typing import TYPE_CHECKING

from app.core.config import settings

if TYPE_CHECKING:
    from typing import Literal


class EmbeddingService:
    """Embedding 服务"""

    def __init__(
        self,
        api_key: str | None = None,
        endpoint: str | None = None,
        model: str = "text-embedding-v2",
    ):
        """初始化 Embedding 服务

        Args:
            api_key: 阿里百炼 API Key
            endpoint: API 端点
            model: Embedding 模型名称
        """
        self.api_key = api_key or settings.DASHSCOPE_EMBEDDING_API_KEY
        self.endpoint = endpoint or settings.DASHSCOPE_EMBEDDING_ENDPOINT
        self.model = model or settings.DASHSCOPE_EMBEDDING_MODEL

        if not self.api_key:
            raise ValueError("DASHSCOPE_EMBEDDING_API_KEY is required")
        if not self.endpoint:
            raise ValueError("DASHSCOPE_EMBEDDING_ENDPOINT is required")

    def embed_text(self, text: str) -> list[float]:
        """将文本转为向量

        Args:
            text: 输入文本

        Returns:
            list[float]: 768 维向量
        """
        return self._call_embedding_api([text])[0]

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """批量将文本转为向量

        Args:
            texts: 输入文本列表

        Returns:
            list[list[float]]: 向量列表
        """
        return self._call_embedding_api(texts)

    def _call_embedding_api(self, texts: list[str]) -> list[list[float]]:
        """调用阿里百炼 Embedding API

        Args:
            texts: 文本列表

        Returns:
            list[list[float]]: 向量列表
        """
        url = f"{self.endpoint}/services/embeddings/text-embedding/text-embedding"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "input": {"texts": texts},
        }

        with httpx.Client(timeout=60.0) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()

            result = response.json()

            # 解析响应格式
            # API 返回格式: {"output": {"embeddings": [{"text": "...", "embedding": [...]}]}}
            embeddings = result.get("output", {}).get("embeddings", [])

            vectors = []
            for item in embeddings:
                embedding = item.get("embedding", [])
                vectors.append(embedding)

            return vectors

    def get_embedding_dimension(self) -> int:
        """获取向量维度

        Returns:
            int: 向量维度 (768)
        """
        return 768


# 全局单例
_embedding_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    """获取全局 Embedding 服务实例

    Returns:
        EmbeddingService: Embedding 服务实例
    """
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service