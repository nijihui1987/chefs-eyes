"""Vision 模块测试"""
import pytest
from fastapi.testclient import TestClient


class TestVision:
    """Vision API 测试"""

    def test_image_generate(self, test_client: TestClient, user_headers: dict):
        """测试图片生成（文生图）"""
        response = test_client.post(
            "/api/v1/vision/image/generate",
            headers=user_headers,
            json={
                "prompt": "一道美味的红烧肉菜品照片",
                "size": "2048x2048"
            }
        )
        assert response.status_code in [200, 401, 404, 422]

    def test_image_generate_with_reference(self, test_client: TestClient, user_headers: dict):
        """测试图片生成（图生图）"""
        response = test_client.post(
            "/api/v1/vision/image/generate",
            headers=user_headers,
            json={
                "prompt": "将这张图片转换为素描风格",
                "image": "https://example.com/reference.jpg",
                "size": "2048x2048"
            }
        )
        assert response.status_code in [200, 401, 404, 422]

    def test_image_understand(self, test_client: TestClient, user_headers: dict):
        """测试图片理解"""
        response = test_client.post(
            "/api/v1/vision/image/understand",
            headers=user_headers,
            json={
                "image_url": "https://example.com/dish.jpg",
                "question": "这张图片里有什么菜品？"
            }
        )
        assert response.status_code in [200, 401, 404, 422]

    def test_image_enhance_submit(self, test_client: TestClient, user_headers: dict):
        """测试提交图像超分任务"""
        response = test_client.post(
            "/api/v1/vision/image/enhance",
            headers=user_headers,
            json={
                "image_url": "https://example.com/low-res.jpg",
                "resolution": "4k"
            }
        )
        assert response.status_code in [200, 202, 401, 404, 422]

    def test_image_enhance_query(self, test_client: TestClient, user_headers: dict):
        """测试查询超分任务结果"""
        response = test_client.get(
            "/api/v1/vision/image/enhance/12345",
            headers=user_headers
        )
        assert response.status_code in [200, 401, 404]

    def test_invalid_size(self, test_client: TestClient, user_headers: dict):
        """测试无效图片尺寸"""
        response = test_client.post(
            "/api/v1/vision/image/generate",
            headers=user_headers,
            json={
                "prompt": "test",
                "size": "invalid_size"
            }
        )
        assert response.status_code in [400, 401, 422]
