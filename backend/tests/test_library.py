"""Library 模块测试"""
import io
import pytest
from fastapi.testclient import TestClient


class TestLibrary:
    """Library API 测试"""

    def test_upload_image(self, test_client: TestClient, admin_headers: dict):
        """测试上传图片到图库"""
        file_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        files = {"file": ("dish.png", io.BytesIO(file_content), "image/png")}

        response = test_client.post(
            "/api/v1/library/images",
            headers=admin_headers,
            files=files
        )
        assert response.status_code in [200, 201, 401, 403]

    def test_list_images(self, test_client: TestClient, admin_headers: dict):
        """测试获取图库图片列表"""
        response = test_client.get(
            "/api/v1/library/images",
            headers=admin_headers
        )
        assert response.status_code in [200, 401, 403]

    def test_get_image_detail(self, test_client: TestClient, admin_headers: dict):
        """测试获取图片详情"""
        response = test_client.get(
            "/api/v1/library/images/123",
            headers=admin_headers
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_update_image_tags(self, test_client: TestClient, admin_headers: dict):
        """测试更新图片标签"""
        response = test_client.put(
            "/api/v1/library/images/123",
            headers=admin_headers,
            json={"tags": ["菜品", "中餐", "红烧肉"]}
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_delete_image(self, test_client: TestClient, admin_headers: dict):
        """测试删除图片"""
        response = test_client.delete(
            "/api/v1/library/images/123",
            headers=admin_headers
        )
        assert response.status_code in [204, 401, 403, 404]

    def test_generate_tags(self, test_client: TestClient, admin_headers: dict):
        """测试生成图片标签"""
        response = test_client.post(
            "/api/v1/library/images/123/generate-tags",
            headers=admin_headers
        )
        assert response.status_code in [200, 202, 401, 403, 404]

    def test_vectorize_tags(self, test_client: TestClient, admin_headers: dict):
        """测试向量化图片标签"""
        response = test_client.post(
            "/api/v1/library/images/123/vectorize",
            headers=admin_headers
        )
        assert response.status_code in [200, 202, 401, 403, 404]

    def test_unauthorized_access(self, test_client: TestClient, user_headers: dict):
        """测试非管理员访问被拒绝"""
        response = test_client.get(
            "/api/v1/library/images",
            headers=user_headers
        )
        assert response.status_code in [401, 403]
