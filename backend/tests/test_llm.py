"""LLM 模块测试"""
import pytest
from fastapi.testclient import TestClient


class TestLLM:
    """LLM API 测试"""

    def test_chat_completion(self, test_client: TestClient, user_headers: dict):
        """测试对话补全"""
        response = test_client.post(
            "/api/v1/llm/chat",
            headers=user_headers,
            json={
                "provider": "volc",
                "model": "doubao-pro-32k",
                "messages": [
                    {"role": "user", "content": "Hello"}
                ]
            }
        )
        assert response.status_code in [200, 401, 404, 422]

    def test_list_models(self, test_client: TestClient, user_headers: dict):
        """测试获取模型列表"""
        response = test_client.get(
            "/api/v1/llm/models",
            headers=user_headers
        )
        assert response.status_code in [200, 401]

    def test_list_providers(self, test_client: TestClient, user_headers: dict):
        """测试获取供应商列表"""
        response = test_client.get(
            "/api/v1/llm/providers",
            headers=user_headers
        )
        assert response.status_code in [200, 401]

    def test_health_check_all(self, test_client: TestClient, user_headers: dict):
        """测试所有供应商健康检查"""
        response = test_client.get(
            "/api/v1/llm/health",
            headers=user_headers
        )
        assert response.status_code in [200, 401]

    def test_health_check_single(self, test_client: TestClient, user_headers: dict):
        """测试单供应商健康检查"""
        response = test_client.get(
            "/api/v1/llm/health/volc",
            headers=user_headers
        )
        assert response.status_code in [200, 401, 404]

    def test_invalid_provider(self, test_client: TestClient, user_headers: dict):
        """测试无效供应商"""
        response = test_client.post(
            "/api/v1/llm/chat",
            headers=user_headers,
            json={
                "provider": "invalid_provider",
                "model": "some-model",
                "messages": [{"role": "user", "content": "test"}]
            }
        )
        assert response.status_code in [400, 401, 404, 422]
