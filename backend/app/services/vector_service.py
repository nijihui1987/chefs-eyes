"""向量服务"""
from typing import Any

from app.adapters.vector.qdrant_adapter import QdrantAdapter
from app.core.config import settings


class VectorService:
    """向量服务"""

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        api_key: str | None = None,
        timeout: int = 30,
    ):
        """初始化向量服务

        Args:
            host: Qdrant 服务器地址（可选，默认从配置读取）
            port: Qdrant 端口（可选，默认从配置读取）
            api_key: API 密钥（可选，用于云版本）
            timeout: 超时时间（秒）
        """
        self._host = host or "localhost"
        self._port = port or settings.QDRANT_PORT
        self._api_key = api_key
        self._timeout = timeout

        self.adapter = QdrantAdapter(
            host=self._host,
            port=self._port,
            api_key=self._api_key,
            timeout=self._timeout,
        )

    def create_collection(
        self,
        collection_name: str,
        vector_size: int,
        distance: str = "COSINE",
        **kwargs
    ) -> bool:
        """创建集合

        Args:
            collection_name: 集合名称
            vector_size: 向量维度
            distance: 距离度量方式 (COSINE, EUCLID, DOT)
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        return self.adapter.create_collection(
            collection_name=collection_name,
            vector_size=vector_size,
            distance=distance,
            **kwargs
        )

    def delete_collection(self, collection_name: str, **kwargs) -> bool:
        """删除集合

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        return self.adapter.delete_collection(collection_name=collection_name, **kwargs)

    def collection_exists(self, collection_name: str, **kwargs) -> bool:
        """检查集合是否存在

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否存在
        """
        return self.adapter.collection_exists(collection_name=collection_name, **kwargs)

    def upsert(
        self,
        collection_name: str,
        points: list[dict],
        **kwargs
    ) -> int:
        """插入或更新向量

        Args:
            collection_name: 集合名称
            points: 向量列表，格式 [{"id": "1", "vector": [0.1, 0.2, ...], "payload": {...}}]
            **kwargs: 其他参数

        Returns:
            int: 插入的向量数量
        """
        success = self.adapter.upsert(collection_name=collection_name, points=points, **kwargs)
        return len(points) if success else 0

    def search(
        self,
        collection_name: str,
        query_vector: list[float],
        limit: int = 10,
        score_threshold: float | None = None,
        query_filter: dict | None = None,
        **kwargs
    ) -> list[dict]:
        """搜索向量

        Args:
            collection_name: 集合名称
            query_vector: 查询向量
            limit: 返回数量
            score_threshold: 分数阈值
            query_filter: 查询过滤器
            **kwargs: 其他参数

        Returns:
            list[dict]: 搜索结果，格式 [{"id": "1", "score": 0.95, "payload": {...}}]
        """
        return self.adapter.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=limit,
            score_threshold=score_threshold,
            query_filter=query_filter,
            **kwargs
        )

    def delete(
        self,
        collection_name: str,
        point_ids: list[str] | None = None,
        filter: dict | None = None,
        **kwargs
    ) -> int:
        """删除向量

        Args:
            collection_name: 集合名称
            point_ids: 向量 ID 列表
            filter: 过滤器条件
            **kwargs: 其他参数

        Returns:
            int: 删除的向量数量
        """
        # 如果使用 filter 且为空，先获取总数
        if filter is not None and point_ids is None:
            try:
                count = self.count(collection_name=collection_name, query_filter=filter)
            except Exception:
                count = 0
        elif point_ids:
            count = len(point_ids)
        else:
            count = 0

        success = self.adapter.delete(
            collection_name=collection_name,
            point_ids=point_ids,
            filter=filter,
            **kwargs
        )
        return count if success else 0

    def get_collections(self) -> list[dict]:
        """获取所有集合信息

        Returns:
            list[dict]: 集合信息列表
        """
        return self.adapter.get_collections()

    def scroll(
        self,
        collection_name: str,
        limit: int = 100,
        offset: str | None = None,
        query_filter: dict | None = None,
        **kwargs
    ) -> tuple[list[dict], str | None]:
        """滚动获取向量（分页）

        Args:
            collection_name: 集合名称
            limit: 每页数量
            offset: 偏移量
            query_filter: 查询过滤器
            **kwargs: 其他参数

        Returns:
            tuple: (向量列表, next_page_id 或 None)
        """
        return self.adapter.scroll(
            collection_name=collection_name,
            limit=limit,
            offset=offset,
            query_filter=query_filter,
            **kwargs
        )

    def count(
        self,
        collection_name: str,
        query_filter: dict | None = None,
        **kwargs
    ) -> int:
        """获取集合中向量的数量

        Args:
            collection_name: 集合名称
            query_filter: 查询过滤器
            **kwargs: 其他参数

        Returns:
            int: 向量数量
        """
        return self.adapter.count(
            collection_name=collection_name,
            query_filter=query_filter,
            **kwargs
        )