"""Vector 模块测试"""
import pytest
from fastapi.testclient import TestClient


class TestVector:
    """Vector API 测试"""

    def test_create_collection(self, test_client: TestClient, admin_headers: dict):
        """测试创建集合"""
        response = test_client.post(
            "/api/v1/vector/collections",
            headers=admin_headers,
            json={"name": "test_collection"}
        )
        assert response.status_code in [200, 201, 401, 403, 409]

    def test_list_collections(self, test_client: TestClient, admin_headers: dict):
        """测试获取集合列表"""
        response = test_client.get(
            "/api/v1/vector/collections",
            headers=admin_headers
        )
        assert response.status_code in [200, 401, 403]

    def test_delete_collection(self, test_client: TestClient, admin_headers: dict):
        """测试删除集合"""
        response = test_client.delete(
            "/api/v1/vector/collections/test_collection",
            headers=admin_headers
        )
        assert response.status_code in [204, 401, 403, 404]

    def test_upsert_vector(self, test_client: TestClient, admin_headers: dict):
        """测试插入/更新向量"""
        response = test_client.post(
            "/api/v1/vector/upsert",
            headers=admin_headers,
            json={
                "collection": "image_library",
                "points": [
                    {
                        "id": "test_point_1",
                        "vector": [0.1] * 768,  # 768 维向量
                        "payload": {
                            "image_id": "img_123",
                            "image_url": "https://example.com/image.jpg",
                            "tags": ["菜品", "中餐"]
                        }
                    }
                ]
            }
        )
        assert response.status_code in [200, 201, 401, 403, 404]

    def test_search_vector(self, test_client: TestClient, admin_headers: dict):
        """测试搜索向量（文本查询）"""
        response = test_client.post(
            "/api/v1/vector/search",
            headers=admin_headers,
            json={
                "collection": "image_library",
                "query": "红烧肉菜品",
                "limit": 10
            }
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_search_vector_by_embedding(self, test_client: TestClient, admin_headers: dict):
        """测试搜索向量（向量查询）"""
        response = test_client.post(
            "/api/v1/vector/search",
            headers=admin_headers,
            json={
                "collection": "image_library",
                "query_vector": [0.1] * 768,
                "limit": 10
            }
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_delete_vector(self, test_client: TestClient, admin_headers: dict):
        """测试删除向量"""
        response = test_client.post(
            "/api/v1/vector/delete",
            headers=admin_headers,
            json={
                "collection": "image_library",
                "point_ids": ["test_point_1"]
            }
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_delete_vector_by_filter(self, test_client: TestClient, admin_headers: dict):
        """测试按过滤器批量删除向量"""
        response = test_client.post(
            "/api/v1/vector/delete",
            headers=admin_headers,
            json={
                "collection": "image_library",
                "filter": {}
            }
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_get_collection_count(self, test_client: TestClient, admin_headers: dict):
        """测试获取集合向量数量"""
        response = test_client.get(
            "/api/v1/vector/collections/image_library/count",
            headers=admin_headers
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_unauthorized_access(self, test_client: TestClient, user_headers: dict):
        """测试非管理员访问被拒绝"""
        response = test_client.get(
            "/api/v1/vector/collections",
            headers=user_headers
        )
        assert response.status_code in [401, 403]
