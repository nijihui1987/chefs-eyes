"""配置 Service"""
import base64
import logging
import os
from typing import Optional

from cryptography.fernet import Fernet
from sqlalchemy.orm import Session

from app.repositories.config_repository import ConfigRepository

logger = logging.getLogger(__name__)


class ConfigService:
    """配置服务"""

    # 加密 key，从环境变量读取
    _ENCRYPTION_KEY = os.getenv("CONFIG_ENCRYPTION_KEY", "").encode()
    if not _ENCRYPTION_KEY:
        # 如果没有设置 key，提示用户配置（生产环境不应该没有 key）
        logger.warning(
            "CONFIG_ENCRYPTION_KEY 环境变量未设置，加密配置将使用临时密钥。"
            "这意味着服务器重启后加密数据将无法解密。请设置 CONFIG_ENCRYPTION_KEY 环境变量。"
        )
        _ENCRYPTION_KEY = Fernet.generate_key()

    _fernet = Fernet(_ENCRYPTION_KEY) if _ENCRYPTION_KEY else None

    def __init__(self, db: Session):
        self.db = db
        self.repo = ConfigRepository(db)

    def _encrypt(self, value: str) -> str:
        """加密值"""
        if not self._fernet:
            return value
        encrypted = self._fernet.encrypt(value.encode())
        return base64.b64encode(encrypted).decode()

    def _decrypt(self, value: str) -> str:
        """解密值"""
        if not self._fernet:
            return value
        try:
            encrypted = base64.b64decode(value.encode())
            decrypted = self._fernet.decrypt(encrypted)
            return decrypted.decode()
        except Exception:
            return value

    def get_config(self, group_key: str, config_key: str, decrypt: bool = True) -> dict | None:
        """获取单个配置"""
        config = self.repo.get_by_group_and_key(group_key, config_key)
        if not config:
            return None

        value = config.config_value
        if config.is_encrypted and decrypt and value:
            value = self._decrypt(value)

        return {
            "id": config.id,
            "group_key": config.group_key,
            "config_key": config.config_key,
            "config_value": value,
            "description": config.description,
            "is_encrypted": config.is_encrypted,
            "created_at": config.created_at,
            "updated_at": config.updated_at,
        }

    def get_group_configs(self, group_key: str, decrypt: bool = True) -> list[dict]:
        """获取分组下所有配置"""
        configs = self.repo.get_by_group(group_key)
        result = []
        for config in configs:
            value = config.config_value
            if config.is_encrypted and decrypt and value:
                value = self._decrypt(value)
            result.append({
                "id": config.id,
                "group_key": config.group_key,
                "config_key": config.config_key,
                "config_value": value,
                "description": config.description,
                "is_encrypted": config.is_encrypted,
                "created_at": config.created_at,
                "updated_at": config.updated_at,
            })
        return result

    def get_all_groups(self) -> list[str]:
        """获取所有分组"""
        return self.repo.get_all_groups()

    def create_config(
        self,
        group_key: str,
        config_key: str,
        config_value: str | None = None,
        description: str | None = None,
        is_encrypted: bool = False,
    ) -> dict:
        """创建配置"""
        if is_encrypted and config_value:
            config_value = self._encrypt(config_value)

        config = self.repo.create(
            group_key=group_key,
            config_key=config_key,
            config_value=config_value,
            description=description,
            is_encrypted=is_encrypted,
        )

        # 返回解密后的值
        value = config.config_value
        if config.is_encrypted and value:
            value = self._decrypt(value)

        return {
            "id": config.id,
            "group_key": config.group_key,
            "config_key": config.config_key,
            "config_value": value,
            "description": config.description,
            "is_encrypted": config.is_encrypted,
            "created_at": config.created_at,
            "updated_at": config.updated_at,
        }

    def update_config(
        self,
        config_id: int,
        config_value: str | None = None,
        description: str | None = None,
        is_encrypted: bool | None = None,
    ) -> dict:
        """更新配置"""
        # 获取现有配置判断是否加密
        existing = self.repo.get_by_id(config_id)

        if config_value is not None and (is_encrypted or existing.is_encrypted):
            config_value = self._encrypt(config_value)

        config = self.repo.update(
            config_id=config_id,
            config_value=config_value,
            description=description,
            is_encrypted=is_encrypted,
        )

        # 返回解密后的值
        value = config.config_value
        if config.is_encrypted and value:
            value = self._decrypt(value)

        return {
            "id": config.id,
            "group_key": config.group_key,
            "config_key": config.config_key,
            "config_value": value,
            "description": config.description,
            "is_encrypted": config.is_encrypted,
            "created_at": config.created_at,
            "updated_at": config.updated_at,
        }

    def delete_config(self, config_id: int) -> None:
        """删除配置"""
        self.repo.delete(config_id)

    def list_configs(self, skip: int = 0, limit: int = 100) -> list[dict]:
        """获取配置列表"""
        configs = self.repo.list(skip=skip, limit=limit)
        result = []
        for config in configs:
            value = config.config_value
            if config.is_encrypted and value:
                value = self._decrypt(value)
            result.append({
                "id": config.id,
                "group_key": config.group_key,
                "config_key": config.config_key,
                "config_value": value,
                "description": config.description,
                "is_encrypted": config.is_encrypted,
                "created_at": config.created_at,
                "updated_at": config.updated_at,
            })
        return result
