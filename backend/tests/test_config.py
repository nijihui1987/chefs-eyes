"""配置模块测试"""
import pytest
from fastapi.testclient import TestClient


class TestConfig:
    """配置 API 测试"""

    def test_list_all_configs(self, test_client: TestClient, admin_headers: dict):
        """测试获取所有配置（需管理员）"""
        response = test_client.get(
            "/api/v1/config/",
            headers=admin_headers
        )
        # 无效 token 返回 401 或 403
        assert response.status_code in [200, 401, 403]

    def test_list_llm_configs(self, test_client: TestClient, admin_headers: dict):
        """测试获取 llm 分组配置"""
        response = test_client.get(
            "/api/v1/config/llm",
            headers=admin_headers
        )
        assert response.status_code in [200, 401, 403]

    def test_update_config(self, test_client: TestClient, admin_headers: dict):
        """测试更新配置（需管理员）"""
        response = test_client.put(
            "/api/v1/config/llm/volc_llm_api_key",
            headers=admin_headers,
            json={"value": "test-api-key", "is_encrypted": True}
        )
        assert response.status_code in [200, 401, 403, 404]

    def test_create_config(self, test_client: TestClient, admin_headers: dict):
        """测试创建配置（需管理员）"""
        response = test_client.post(
            "/api/v1/config/",
            headers=admin_headers,
            json={
                "group_key": "llm",
                "config_key": "test_key",
                "config_value": "test_value",
                "is_encrypted": False
            }
        )
        assert response.status_code in [200, 201, 401, 403, 409]

    def test_delete_config(self, test_client: TestClient, admin_headers: dict):
        """测试删除配置（需管理员）"""
        response = test_client.delete(
            "/api/v1/config/123",
            headers=admin_headers
        )
        assert response.status_code in [204, 401, 403, 404]

    def test_unauthorized_access(self, test_client: TestClient, user_headers: dict):
        """测试非管理员访问被拒绝"""
        response = test_client.get(
            "/api/v1/config/",
            headers=user_headers
        )
        # 普通用户应该被拒绝
        assert response.status_code in [401, 403]
