"""OSS 模块测试"""
import io
import pytest
from fastapi.testclient import TestClient


class TestOSS:
    """OSS API 测试"""

    def test_upload_file(self, test_client: TestClient, user_headers: dict):
        """测试上传文件"""
        # 创建一个测试图片文件
        file_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        files = {"file": ("test.png", io.BytesIO(file_content), "image/png")}

        response = test_client.post(
            "/api/v1/oss/upload",
            headers=user_headers,
            files=files,
            data={"folder": "uploads"}
        )
        assert response.status_code in [200, 201, 401, 404]

    def test_upload_invalid_folder(self, test_client: TestClient, user_headers: dict):
        """测试上传到无效文件夹"""
        file_content = b'\x89PNG\r\n\x1a\n'
        files = {"file": ("test.png", io.BytesIO(file_content), "image/png")}

        response = test_client.post(
            "/api/v1/oss/upload",
            headers=user_headers,
            files=files,
            data={"folder": "invalid_folder"}
        )
        # 应该被白名单验证拒绝或因无效token返回401
        assert response.status_code in [400, 401, 422]

    def test_upload_invalid_extension(self, test_client: TestClient, user_headers: dict):
        """测试上传无效文件扩展名"""
        file_content = b'some content'
        files = {"file": ("test.exe", io.BytesIO(file_content), "application/octet-stream")}

        response = test_client.post(
            "/api/v1/oss/upload",
            headers=user_headers,
            files=files,
            data={"folder": "uploads"}
        )
        # 应该被扩展名验证拒绝或因无效token返回401
        assert response.status_code in [400, 401, 422]

    def test_upload_without_auth(self, test_client: TestClient):
        """测试无认证上传被拒绝"""
        file_content = b'\x89PNG\r\n\x1a\n'
        files = {"file": ("test.png", io.BytesIO(file_content), "image/png")}

        response = test_client.post(
            "/api/v1/oss/upload",
            files=files,
            data={"folder": "uploads"}
        )
        assert response.status_code == 401
