"""背景匹配服务

负责调用 Qdrant 向量数据库进行背景图匹配
"""

import logging
import re
from typing import Optional

from sqlalchemy.orm import Session

from app.schemas.smart_slice import BackgroundMatchRequest, BackgroundMatchResponse, BackgroundMatchItem
from app.services.embedding_service import get_embedding_service
from app.services.vector_service import VectorService

logger = logging.getLogger(__name__)


class BackgroundMatchingService:
    """背景匹配服务"""

    # 背景图向量集合名称
    BACKGROUND_COLLECTION = "backgrounds"

    def __init__(self, db: Session):
        self.db = db

    async def match_background(self, request: BackgroundMatchRequest) -> BackgroundMatchResponse:
        """
        背景图匹配

        Args:
            request: 匹配请求

        Returns:
            BackgroundMatchResponse: 匹配结果
        """
        # 组合查询文本
        query_parts = [request.dish_name]
        if request.recognized_items:
            query_parts.extend(request.recognized_items[:3])  # 最多使用3个食材
        query_text = " ".join(query_parts) + " 餐饮背景图"

        try:
            # 获取文本向量
            embedding_service = get_embedding_service()
            query_vector = embedding_service.embed_text(query_text)

            # 搜索向量数据库
            vector_service = VectorService()
            results = vector_service.search(
                collection_name=self.BACKGROUND_COLLECTION,
                query_vector=query_vector,
                limit=request.limit,
                score_threshold=None,  # 暂时去掉阈值以便测试
            )

            # 解析结果
            backgrounds = []
            for result in results:
                payload = result.get("payload", {})
                # 兼容新旧两种格式：
                # 新格式：payload 中有 filename，用配置拼接
                # 旧格式：payload 中有 url，直接使用
                filename = payload.get("filename", "")
                original_url = payload.get("url", "")

                if filename:
                    # 新格式：从 filename 构造 URL
                    from app.core.config import settings
                    url = f"{settings.BACKGROUND_IMAGE_URL}/{filename}"
                elif original_url:
                    # 旧格式：直接使用存储的 URL
                    url = original_url
                else:
                    continue

                backgrounds.append(
                    BackgroundMatchItem(
                        url=url,
                        score=result.get("score", 0.0),
                    )
                )

            return BackgroundMatchResponse(backgrounds=backgrounds)

        except Exception as e:
            # 如果向量搜索失败，返回空结果
            logger.error(f"背景匹配失败: {e}")
            return BackgroundMatchResponse(backgrounds=[])

    def convert_thumb_url_to_original(self, urls: list[str]) -> list[str]:
        """
        将缩略图 URL 转换为原图 URL

        兼容旧数据：recognized_data 中存储的是缩略图路径
        需要从配置获取路径前缀进行转换

        转换规则：
        https://www.asher2016.cn/bgpic/thumb_pic/thumb_XXX.png
        ->
        https://www.asher2016.cn/bgpic/images/pic/XXX.png

        Args:
            urls: 缩略图 URL 列表

        Returns:
            list[str]: 原图 URL 列表
        """
        if not urls:
            return urls

        from app.core.config import settings

        converted = []
        for url in urls:
            # 匹配缩略图格式
            match = re.match(r'(https://www\.asher2016\.cn/bgpic/)thumb_pic/thumb_(\d+)\.png', url)
            if match:
                # 使用配置中的路径前缀
                image_id = match.group(2)
                new_url = f"{settings.BACKGROUND_IMAGE_URL}/{image_id}.png"
                converted.append(new_url)
            else:
                # 已经是原图格式或其他格式，直接保留
                converted.append(url)
        return converted