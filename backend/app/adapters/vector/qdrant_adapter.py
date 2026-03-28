"""Qdrant 向量数据库适配器"""
from abc import ABC, abstractmethod
from typing import Any


class VectorAdapter(ABC):
    """向量适配器基类"""

    @abstractmethod
    def create_collection(self, collection_name: str, vector_size: int, distance: str = "COSINE", **kwargs) -> bool:
        """创建集合

        Args:
            collection_name: 集合名称
            vector_size: 向量维度
            distance: 距离度量方式 (COSINE, EUCLID, DOT)
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str, **kwargs) -> bool:
        """删除集合

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
    def collection_exists(self, collection_name: str, **kwargs) -> bool:
        """检查集合是否存在

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否存在
        """
        pass

    @abstractmethod
    def upsert(
        self,
        collection_name: str,
        points: list[dict],
        **kwargs
    ) -> bool:
        """插入或更新向量

        Args:
            collection_name: 集合名称
            points: 向量列表，格式 [{"id": "1", "vector": [0.1, 0.2, ...], "payload": {"text": "hello"}}]
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    def delete(
        self,
        collection_name: str,
        point_ids: list[str],
        **kwargs
    ) -> bool:
        """删除向量

        Args:
            collection_name: 集合名称
            point_ids: 向量 ID 列表
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        pass


class QdrantAdapter(VectorAdapter):
    """Qdrant 向量数据库适配器"""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333,
        api_key: str | None = None,
        timeout: int = 30,
        **kwargs
    ):
        """初始化 Qdrant 客户端

        Args:
            host: Qdrant 服务器地址
            port: Qdrant 端口
            api_key: API 密钥（可选，用于云版本）
            timeout: 超时时间（秒）
            **kwargs: 其他参数
        """
        self.host = host
        self.port = port
        self.api_key = api_key
        self.timeout = timeout
        self._client = None

    @property
    def client(self):
        """懒加载 Qdrant 客户端"""
        if self._client is None:
            from qdrant_client import QdrantClient
            self._client = QdrantClient(
                host=self.host,
                port=self.port,
                api_key=self.api_key,
                timeout=self.timeout,
            )
        return self._client

    def _to_distance_enum(self, distance: str):
        """将字符串转换为 Distance 枚举"""
        from qdrant_client.models import Distance
        distance_map = {
            "COSINE": Distance.COSINE,
            "EUCLID": Distance.EUCLID,
            "DOT": Distance.DOT,
        }
        return distance_map.get(distance.upper(), Distance.COSINE)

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
        from qdrant_client.models import VectorParams

        try:
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=self._to_distance_enum(distance),
                ),
                **kwargs
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to create collection {collection_name}: {e}")

    def delete_collection(self, collection_name: str, **kwargs) -> bool:
        """删除集合

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        try:
            self.client.delete_collection(
                collection_name=collection_name,
                **kwargs
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to delete collection {collection_name}: {e}")

    def collection_exists(self, collection_name: str, **kwargs) -> bool:
        """检查集合是否存在

        Args:
            collection_name: 集合名称
            **kwargs: 其他参数

        Returns:
            bool: 是否存在
        """
        try:
            return self.client.collection_exists(collection_name=collection_name, **kwargs)
        except Exception as e:
            raise RuntimeError(f"Failed to check collection existence {collection_name}: {e}")

    def upsert(
        self,
        collection_name: str,
        points: list[dict],
        **kwargs
    ) -> bool:
        """插入或更新向量

        Args:
            collection_name: 集合名称
            points: 向量列表，格式 [{"id": "1", "vector": [0.1, 0.2, ...], "payload": {...}}]
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        from qdrant_client.models import PointStruct

        try:
            points_list = []
            for point in points:
                points_list.append(
                    PointStruct(
                        id=point["id"],
                        vector=point["vector"],
                        payload=point.get("payload", {}),
                    )
                )

            self.client.upsert(
                collection_name=collection_name,
                points=points_list,
                **kwargs
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to upsert points to {collection_name}: {e}")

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
            query_filter: 查询过滤器 (Qdrant 的 Filter 对象)
            **kwargs: 其他参数

        Returns:
            list[dict]: 搜索结果，格式 [{"id": "1", "score": 0.95, "payload": {...}}]
        """
        try:
            search_params = {"limit": limit}
            if score_threshold is not None:
                search_params["score_threshold"] = score_threshold
            if query_filter is not None:
                search_params["query_filter"] = query_filter

            query_response = self.client.query_points(
                collection_name=collection_name,
                query=query_vector,
                **search_params,
                **kwargs
            )

            return [
                {
                    "id": str(result.id),
                    "score": result.score,
                    "payload": result.payload,
                }
                for result in query_response.points
            ]
        except Exception as e:
            raise RuntimeError(f"Failed to search in {collection_name}: {e}")

    def delete(
        self,
        collection_name: str,
        point_ids: list[str],
        **kwargs
    ) -> bool:
        """删除向量

        Args:
            collection_name: 集合名称
            point_ids: 向量 ID 列表
            **kwargs: 其他参数

        Returns:
            bool: 是否成功
        """
        from qdrant_client.models import Filter, FieldCondition, MatchAny

        try:
            # 使用 Filter 删除多个点
            filter_condition = Filter(
                must=[
                    FieldCondition(
                        key="id",
                        match=MatchAny(any=point_ids),
                    )
                ]
            )

            self.client.delete(
                collection_name=collection_name,
                points_selector=filter_condition,
                **kwargs
            )
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to delete points from {collection_name}: {e}")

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
            offset: 偏移量（上一页返回的 next_page_id）
            query_filter: 查询过滤器
            **kwargs: 其他参数

        Returns:
            tuple: (向量列表, next_page_id 或 None)
        """
        try:
            results, next_page_id = self.client.scroll(
                collection_name=collection_name,
                limit=limit,
                offset=offset,
                query_filter=query_filter,
                **kwargs
            )

            points = [
                {
                    "id": str(result.id),
                    "vector": result.vector,
                    "payload": result.payload,
                }
                for result in results
            ]

            return points, next_page_id
        except Exception as e:
            raise RuntimeError(f"Failed to scroll in {collection_name}: {e}")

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
        try:
            result = self.client.count(
                collection_name=collection_name,
                query_filter=query_filter,
                **kwargs
            )
            return result.count
        except Exception as e:
            raise RuntimeError(f"Failed to count in {collection_name}: {e}")

    def get_collections(self) -> list[str]:
        """获取所有集合名称

        Returns:
            list[str]: 集合名称列表
        """
        try:
            collections = self.client.get_collections()
            return [col.name for col in collections.collections]
        except Exception as e:
            raise RuntimeError(f"Failed to get collections: {e}")
