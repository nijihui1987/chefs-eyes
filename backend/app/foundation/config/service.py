"""系统配置服务层

提供配置的业务逻辑处理，包括加密存储和配置变更事件。
"""
import base64
import logging
import os
from typing import Dict, List, Optional

from cryptography.fernet import Fernet
from sqlalchemy.orm import Session

from app.core.event import (
    SystemConfigChangedEvent,
    publish_event,
    EVENT_SYSTEM_CONFIG_CHANGED,
)
from app.foundation.config.repo import ConfigRepository

logger = logging.getLogger(__name__)


class ConfigService:
    """配置服务"""

    # 加密 key，从环境变量读取
    _ENCRYPTION_KEY = os.getenv("CONFIG_ENCRYPTION_KEY", "").encode()
    if not _ENCRYPTION_KEY:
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
        """加密值

        Args:
            value: 明文值

        Returns:
            加密后的值
        """
        if not self._fernet:
            return value
        encrypted = self._fernet.encrypt(value.encode())
        return base64.b64encode(encrypted).decode()

    def _decrypt(self, value: str) -> str:
        """解密值

        Args:
            value: 加密值

        Returns:
            解密后的明文
        """
        if not self._fernet:
            return value
        try:
            encrypted = base64.b64decode(value.encode())
            decrypted = self._fernet.decrypt(encrypted)
            return decrypted.decode()
        except Exception:
            return value

    def get_config(
        self,
        group: str,
        key: str,
        default: Optional[str] = None,
        decrypt: bool = True,
    ) -> Optional[str]:
        """获取配置值

        Args:
            group: 分组键
            key: 配置键
            default: 默认值
            decrypt: 是否解密

        Returns:
            配置值或默认值
        """
        config = self.repo.get(group, key)
        if not config:
            return default

        value = config.config_value
        if config.is_encrypted and decrypt and value:
            value = self._decrypt(value)
        return value if value is not None else default

    def set_config(
        self,
        group: str,
        key: str,
        value: str,
        encrypted: bool = False,
        description: Optional[str] = None,
        is_public: bool = False,
        operator_id: Optional[str] = None,
    ) -> Dict:
        """设置配置值

        Args:
            group: 分组键
            key: 配置键
            value: 配置值
            encrypted: 是否加密存储
            description: 配置描述
            is_public: 是否公开
            operator_id: 操作者ID

        Returns:
            更新后的配置信息
        """
        old_config = self.repo.get(group, key)
        old_value = old_config.config_value if old_config else None

        # 如果是加密配置，先加密值
        stored_value = self._encrypt(value) if encrypted else value

        if old_config:
            # 更新现有配置
            config = self.repo.update(
                group_key=group,
                config_key=key,
                config_value=stored_value,
                description=description,
                is_encrypted=encrypted,
                is_public=is_public,
            )
        else:
            # 创建新配置
            config = self.repo.create(
                group_key=group,
                config_key=key,
                config_value=stored_value,
                description=description,
                is_encrypted=encrypted,
                is_public=is_public,
            )

        # 发布配置变更事件
        self.emit_config_changed(group, key, old_value, value, operator_id)

        # 返回解密后的值
        return {
            "group_key": config.group_key,
            "config_key": config.config_key,
            "config_value": value,
            "description": config.description,
            "is_encrypted": config.is_encrypted,
            "is_public": config.is_public,
        }

    def get_group(self, group: str, decrypt: bool = True) -> Dict[str, str]:
        """获取分组下的所有配置

        Args:
            group: 分组键
            decrypt: 是否解密

        Returns:
            配置键值对字典
        """
        configs = self.repo.get_by_group(group)
        result = {}
        for config in configs:
            value = config.config_value or ""
            if config.is_encrypted and decrypt:
                value = self._decrypt(value)
            result[config.config_key] = value
        return result

    def get_public_configs(self, decrypt: bool = True) -> Dict[str, Dict[str, str]]:
        """获取所有公开配置（供客户端使用）

        Args:
            decrypt: 是否解密

        Returns:
            分组 -> 配置键值对字典
        """
        configs = self.repo.get_public_configs()
        result: Dict[str, Dict[str, str]] = {}

        for config in configs:
            if config.group_key not in result:
                result[config.group_key] = {}

            value = config.config_value or ""
            if config.is_encrypted and decrypt:
                value = self._decrypt(value)
            result[config.group_key][config.config_key] = value

        return result

    def emit_config_changed(
        self,
        group: str,
        key: str,
        old_value: Optional[str],
        new_value: str,
        operator_id: Optional[str] = None,
    ) -> None:
        """发布配置变更事件

        Args:
            group: 分组键
            key: 配置键
            old_value: 旧值
            new_value: 新值
            operator_id: 操作者ID
        """
        event = SystemConfigChangedEvent(
            config_key=f"{group}:{key}",
            old_value=old_value,
            new_value=new_value,
            operator_id=operator_id or "",
        )
        publish_event(event)
        logger.info(f"配置变更事件已发布: {group}:{key}")

    def delete_config(
        self,
        group: str,
        key: str,
        operator_id: Optional[str] = None,
    ) -> bool:
        """删除配置

        Args:
            group: 分组键
            key: 配置键
            operator_id: 操作者ID

        Returns:
            True 删除成功
        """
        old_config = self.repo.get(group, key)
        old_value = old_config.config_value if old_config else None

        result = self.repo.delete(group, key)

        # 发布配置变更事件
        self.emit_config_changed(group, key, old_value, None, operator_id)

        return result

    def initialize_default_configs(self) -> None:
        """初始化默认配置

        预置以下配置项：
        - system: site_name, allow_register, default_role
        - ui: primary_color, logo_url
        - api: rate_limit_enabled, rate_limit_requests
        """
        default_configs = {
            "system": {
                "site_name": ("主厨相机", False, False, "网站名称"),
                "allow_register": ("true", False, True, "是否允许注册"),
                "default_role": ("user", False, True, "默认用户角色"),
            },
            "ui": {
                "primary_color": ("#1a1a1a", False, True, "主题色"),
                "logo_url": ("/static/logo.png", False, True, "Logo URL"),
            },
            "api": {
                "rate_limit_enabled": ("true", False, True, "是否启用速率限制"),
                "rate_limit_requests": ("100", False, True, "速率限制请求数"),
            },
        }

        for group, configs in default_configs.items():
            for key, (value, encrypted, is_public, desc) in configs.items():
                existing = self.repo.get(group, key)
                if not existing:
                    self.set_config(
                        group=group,
                        key=key,
                        value=value,
                        encrypted=encrypted,
                        description=desc,
                        is_public=is_public,
                    )


# 全局配置服务实例（用于依赖注入）
def get_config_service(db: Session) -> ConfigService:
    """获取配置服务实例

    Args:
        db: 数据库会话

    Returns:
        ConfigService 实例
    """
    return ConfigService(db)


# 导出便捷访问的属性（需要通过依赖注入使用）
config_service: ConfigService = None  # type: ignore
