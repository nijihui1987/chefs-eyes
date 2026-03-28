"""插件配置管理器

集成插件启用/禁用与配置管理。
"""
import logging
from typing import Callable, Dict, Optional

from sqlalchemy.orm import Session

from app.infrastructure.feature.service import FeatureService

logger = logging.getLogger(__name__)


class FeatureManager:
    """插件配置管理器

    负责插件启用时初始化默认配置，以及插件禁用时的配置清理。
    """

    def __init__(self, db: Session):
        self.db = db
        self.service = FeatureService(db)
        # 注册的插件及其默认配置
        self._registered_plugins: Dict[str, Dict[str, tuple]] = {}

    def register_plugin(
        self,
        plugin_id: str,
        default_configs: Optional[Dict[str, tuple]] = None,
    ) -> None:
        """注册插件及其默认配置

        Args:
            plugin_id: 插件标识
            default_configs: 默认配置，格式为 {key: (value, description)}
        """
        self._registered_plugins[plugin_id] = default_configs or {}
        logger.info(f"插件 {plugin_id} 已注册，默认配置: {default_configs}")

    def unregister_plugin(self, plugin_id: str) -> None:
        """注销插件

        Args:
            plugin_id: 插件标识
        """
        if plugin_id in self._registered_plugins:
            del self._registered_plugins[plugin_id]
            logger.info(f"插件 {plugin_id} 已注销")

    def enable_plugin(
        self,
        plugin_id: str,
        clear_existing: bool = False,
    ) -> None:
        """启用插件

        当插件启用时，初始化默认配置（如果不存在）。

        Args:
            plugin_id: 插件标识
            clear_existing: 是否清除现有配置（重新初始化）
        """
        if clear_existing:
            # 清除现有配置
            count = self.service.repo.delete_by_plugin(plugin_id)
            logger.info(f"已清除插件 {plugin_id} 的 {count} 条配置")

        # 初始化默认配置
        if plugin_id in self._registered_plugins:
            default_configs = self._registered_plugins[plugin_id]
            self.service.init_plugin_configs(plugin_id, default_configs)
            logger.info(f"插件 {plugin_id} 默认配置已初始化")

    def disable_plugin(
        self,
        plugin_id: str,
        keep_config: bool = True,
    ) -> None:
        """禁用插件

        当插件禁用时，可选择保留或清除配置。

        Args:
            plugin_id: 插件标识
            keep_config: 是否保留配置（True 保留，False 清除）
        """
        if not keep_config:
            count = self.service.repo.delete_by_plugin(plugin_id)
            logger.info(f"已清除插件 {plugin_id} 的 {count} 条配置")
        else:
            logger.info(f"插件 {plugin_id} 配置已保留")

    def is_plugin_enabled(self, plugin_id: str) -> bool:
        """检查插件是否已启用（有配置）

        Args:
            plugin_id: 插件标识

        Returns:
            True 如果插件有配置
        """
        configs = self.service.get_plugin_configs(plugin_id)
        return len(configs) > 0

    def get_plugin_config(
        self,
        plugin_id: str,
        key: str,
        default: Optional[str] = None,
    ) -> Optional[str]:
        """获取插件配置

        Args:
            plugin_id: 插件标识
            key: 配置键
            default: 默认值

        Returns:
            配置值或默认值
        """
        return self.service.get_config(plugin_id, key, default=default)


# 全局插件管理器实例（需要通过依赖注入使用）
_feature_manager: Optional[FeatureManager] = None


def get_feature_manager(db: Session) -> FeatureManager:
    """获取功能配置管理器实例

    Args:
        db: 数据库会话

    Returns:
        FeatureManager 实例
    """
    global _feature_manager
    if _feature_manager is None:
        _feature_manager = FeatureManager(db)
    return _feature_manager


def init_feature_manager(db: Session) -> FeatureManager:
    """初始化功能配置管理器

    Args:
        db: 数据库会话

    Returns:
        FeatureManager 实例
    """
    global _feature_manager
    _feature_manager = FeatureManager(db)
    return _feature_manager