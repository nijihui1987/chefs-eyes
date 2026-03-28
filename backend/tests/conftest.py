"""测试配置文件"""
import os
import sys
from typing import Generator

import pytest
from fastapi.testclient import TestClient

# 确保 app 模块在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def test_settings():
    """测试配置"""
    return {
        "SECRET_KEY": "test-secret-key-for-testing-only",
        "DATABASE_URL": "sqlite:///:memory:",
        "ALGORITHM": "HS256",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 60,
    }


@pytest.fixture(scope="session")
def test_client() -> Generator:
    """测试客户端 - 注意：需要先导入正确的 app 模块"""
    # 动态导入以避免循环导入
    from app.main import app

    with TestClient(app) as client:
        yield client


@pytest.fixture
def admin_headers():
    """管理员认证头 - 需要有效的 token"""
    # TODO: 在测试前获取有效的 admin token
    return {"Authorization": "Bearer <admin_token>"}


@pytest.fixture
def user_headers():
    """普通用户认证头 - 需要有效的 token"""
    # TODO: 在测试前获取有效的 user token
    return {"Authorization": "Bearer <user_token>"}
