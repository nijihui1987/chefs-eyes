"""图库 Service"""
import asyncio
import os
import uuid
from typing import Optional

import dashscope
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.models.library import VectorStatus
from app.repositories.library_repository import LibraryRepository
from app.services.oss_service import get_oss_service


logger = get_logger("library_service")

# 图库集合名称
LIBRARY_COLLECTION = "library_images"


class LibraryService:
    """图库服务"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = LibraryRepository(db)

    def _get_oss_service(self):
        """获取 OSS 服务"""
        return get_oss_service()

    def _get_qdrant_adapter(self):
        """获取 Qdrant 适配器"""
        from app.adapters.vector.qdrant_adapter import QdrantAdapter
        return QdrantAdapter(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333")),
            api_key=os.getenv("QDRANT_API_KEY"),
        )

    async def upload_image(self, file_content: bytes, filename: str, content_type: str) -> dict:
        """上传图片到图库

        Args:
            file_content: 文件内容
            filename: 文件名
            content_type: MIME 类型

        Returns:
            dict: 图片信息
        """
        oss = self._get_oss_service()

        # 生成唯一文件名
        ext = os.path.splitext(filename)[1] or ".jpg"
        object_key = f"library/{uuid.uuid4()}{ext}"

        # 上传到 OSS
        result = oss.upload_data(object_key, file_content, content_type)
        if not result["success"]:
            raise RuntimeError(f"OSS 上传失败: {result.get('status')}")

        url = result["object_url"]

        # 创建数据库记录
        image = self.repo.create(
            url=url,
            tags=[],
            vector_status=VectorStatus.PENDING_TAGS.value,
        )

        return {
            "id": image.id,
            "url": image.url,
            "tags": image.get_tags(),
            "vector_status": image.vector_status,
            "created_at": image.created_at,
        }

    async def get_image(self, image_id: str) -> dict:
        """获取图片详情"""
        image = self.repo.get_by_id(image_id)
        return self._image_to_dict(image)

    async def list_images(self, page: int = 1, page_size: int = 20) -> dict:
        """获取图片列表"""
        skip = (page - 1) * page_size
        images, total = self.repo.list(skip=skip, limit=page_size)

        return {
            "images": [self._image_to_dict(img) for img in images],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def update_image_tags(self, image_id: str, tags: list[str]) -> dict:
        """更新图片标签"""
        image = self.repo.update_tags(image_id, tags)
        return self._image_to_dict(image)

    async def delete_image(self, image_id: str) -> None:
        """删除图片"""
        image = self.repo.get_by_id(image_id)

        # 从 OSS 删除
        try:
            oss = self._get_oss_service()
            # 从 URL 提取 object_key
            object_key = self._extract_object_key(image.url)
            if object_key:
                oss.delete_file(object_key)
        except Exception as e:
            logger.warning(f"删除 OSS 文件失败: {e}")

        # 从 Qdrant 删除向量
        try:
            qdrant = self._get_qdrant_adapter()
            if qdrant.collection_exists(LIBRARY_COLLECTION):
                qdrant.delete(LIBRARY_COLLECTION, [image_id])
        except Exception as e:
            logger.warning(f"删除 Qdrant 向量失败: {e}")

        # 删除数据库记录
        self.repo.delete(image_id)

    async def generate_tags(self, image_id: str) -> dict:
        """生成图片标签

        使用阿里百炼 qwen-vl-plus 模型分析图片内容，生成 3-5 个关键词标签。
        """
        image = self.repo.get_by_id(image_id)

        # 调用 qwen-vl-plus 生成标签
        try:
            prompt = """请分析这张图片，提取3-5个关键词标签，用于图片检索。
标签应该是简短的词语，如：菜品、风景、人物、动物等。
请直接输出标签，用逗号分隔，不要其他解释。"""

            response = await asyncio.to_thread(
                dashscope.MultiModalConversation.call,
                model="qwen-vl-plus",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"image": image.url},
                            {"text": prompt}
                        ]
                    }
                ]
            )

            if response.status_code == 200:
                # 解析响应，提取标签
                content = response.output.choices[0].message.content
                # 简单处理：按换行或逗号分割
                tags = self._parse_tags_from_response(content)

                # 更新数据库
                image = self.repo.update_tags(image_id, tags)
                # 更新状态为 pending_vector
                image = self.repo.update_vector_status(
                    image_id,
                    VectorStatus.PENDING_VECTOR.value
                )

                return {
                    "id": image.id,
                    "tags": image.get_tags(),
                    "vector_status": image.vector_status,
                }
            else:
                error_msg = f"DashScope API error: {response.code} - {response.message}"
                self.repo.update_vector_status(
                    image_id,
                    VectorStatus.FAILED.value,
                    error_message=error_msg
                )
                raise RuntimeError(error_msg)

        except Exception as e:
            error_msg = f"生成标签失败: {str(e)}"
            logger.error(error_msg)
            self.repo.update_vector_status(
                image_id,
                VectorStatus.FAILED.value,
                error_message=error_msg
            )
            raise

    async def vectorize_tags(self, image_id: str) -> dict:
        """将图片标签向量化并存入 Qdrant"""
        image = self.repo.get_by_id(image_id)
        tags = image.get_tags()

        if not tags:
            raise ValueError("图片没有标签，请先生成标签")

        try:
            # 获取配置
            embedding_model = os.getenv("LIBRARY_EMBEDDING_MODEL", "text-embedding-v2")
            api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("DASHSCOPE_API_KEY")

            if not api_key:
                raise ValueError("DASHSCOPE_API_KEY 未配置")

            dashscope.api_key = api_key

            # 1. 将标签文本合并并获取 embedding
            tags_text = "，".join(tags)
            embedding_response = await asyncio.to_thread(
                dashscope.TextEmbedding.call,
                model=embedding_model,
                input=tags_text
            )

            if embedding_response.status_code != 200:
                raise RuntimeError(f"Embedding API error: {embedding_response.code}")

            vector = embedding_response.output.embedding[0].embedding

            # 2. 确保 Qdrant 集合存在
            qdrant = self._get_qdrant_adapter()
            vector_size = len(vector)

            if not qdrant.collection_exists(LIBRARY_COLLECTION):
                qdrant.create_collection(
                    collection_name=LIBRARY_COLLECTION,
                    vector_size=vector_size,
                    distance="COSINE"
                )

            # 3. 存入 Qdrant
            qdrant.upsert(
                collection_name=LIBRARY_COLLECTION,
                points=[{
                    "id": image_id,
                    "vector": vector,
                    "payload": {
                        "url": image.url,
                        "tags": tags,
                        "tags_text": tags_text,
                    }
                }]
            )

            # 4. 更新状态为 ready
            image = self.repo.update_vector_status(
                image_id,
                VectorStatus.READY.value
            )

            return {
                "id": image.id,
                "tags": image.get_tags(),
                "vector_status": image.vector_status,
            }

        except Exception as e:
            error_msg = f"向量化失败: {str(e)}"
            logger.error(error_msg)
            self.repo.update_vector_status(
                image_id,
                VectorStatus.FAILED.value,
                error_message=error_msg
            )
            raise

    def _image_to_dict(self, image) -> dict:
        """将图片对象转换为字典"""
        return {
            "id": image.id,
            "url": image.url,
            "tags": image.get_tags(),
            "vector_status": image.vector_status,
            "error_message": image.error_message,
            "created_at": image.created_at,
            "updated_at": image.updated_at,
        }

    def _extract_object_key(self, url: str) -> Optional[str]:
        """从 OSS URL 提取 object_key"""
        # URL 格式: https://bucket.endpoint/object_key
        if "/library/" in url:
            return url.split("/library/")[-1]
        return None

    def _parse_tags_from_response(self, content: str) -> list[str]:
        """从模型响应中解析标签"""
        # 移除引号和多余空白
        content = content.strip().strip('"').strip("'")

        # 按换行或逗号分割
        if "\n" in content:
            tags = content.split("\n")
        elif "，" in content:  # 中文逗号
            tags = content.split("，")
        elif "," in content:
            tags = content.split(",")
        else:
            tags = [content]

        # 清理每个标签
        tags = [t.strip().strip("、").strip() for t in tags if t.strip()]
        # 去重并限制数量
        tags = list(dict.fromkeys(tags))[:5]

        return tags