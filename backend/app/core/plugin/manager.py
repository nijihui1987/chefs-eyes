"""插件管理器"""
import importlib
import logging
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI

from .base import Plugin
from .interface import PluginInterface, PluginMetadata

logger = logging.getLogger(__name__)


class PluginManager:
    """
    插件管理器（单例模式）

    负责插件的发现、注册、加载和卸载
    """
    _instance: "PluginManager | None" = None
    _initialized: bool = False

    def __new__(cls) -> "PluginManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._plugins: dict[str, Plugin] = {}
        self._enabled_plugins: set[str] = set()
        self._plugin_interfaces: dict[str, PluginInterface] = {}
        self._scan_paths: list[Path] = []
        self._initialized = True

    @property
    def plugins(self) -> dict[str, Plugin]:
        """获取所有已注册的插件"""
        return self._plugins

    @property
    def enabled_plugins(self) -> set[str]:
        """获取所有已启用的插件 ID"""
        return self._enabled_plugins

    def add_scan_path(self, path: Path | str) -> None:
        """添加插件扫描路径"""
        path_obj = Path(path) if isinstance(path, str) else path
        if path_obj.exists() and path_obj.is_dir():
            self._scan_paths.append(path_obj)
            logger.info(f"Added plugin scan path: {path_obj}")
        else:
            logger.warning(f"Plugin scan path does not exist: {path_obj}")

    def scan_plugins(self) -> list[str]:
        """
        扫描插件目录，发现所有插件

        Returns:
            发现的插件 ID 列表
        """
        discovered = []
        for scan_path in self._scan_paths:
            if not scan_path.exists():
                continue

            for entry in scan_path.iterdir():
                if not entry.is_dir():
                    continue

                # 检查是否为插件目录（包含 plugin.yaml）
                plugin_yaml = entry / "plugin.yaml"
                if plugin_yaml.exists():
                    plugin_id = entry.name
                    discovered.append(plugin_id)
                    logger.info(f"Discovered plugin: {plugin_id}")

        return discovered

    def register(self, plugin: Plugin) -> None:
        """
        注册插件

        Args:
            plugin: 插件实例
        """
        plugin_id = plugin.id

        if plugin_id in self._plugins:
            logger.warning(f"Plugin {plugin_id} already registered, skipping")
            return

        plugin.manager = self
        self._plugins[plugin_id] = plugin
        logger.info(f"Registered plugin: {plugin_id} ({plugin.name})")

    def unregister(self, plugin_id: str) -> None:
        """
        注销插件

        Args:
            plugin_id: 插件 ID
        """
        if plugin_id not in self._plugins:
            logger.warning(f"Plugin {plugin_id} not found, cannot unregister")
            return

        plugin = self._plugins[plugin_id]
        plugin.unregister()

        if plugin_id in self._enabled_plugins:
            self._enabled_plugins.remove(plugin_id)

        del self._plugins[plugin_id]
        logger.info(f"Unregistered plugin: {plugin_id}")

    def enable(self, plugin_id: str) -> bool:
        """
        启用插件

        Args:
            plugin_id: 插件 ID

        Returns:
            是否成功启用
        """
        if plugin_id not in self._plugins:
            logger.error(f"Cannot enable plugin {plugin_id}: not found")
            return False

        if plugin_id in self._enabled_plugins:
            logger.info(f"Plugin {plugin_id} already enabled")
            return True

        plugin = self._plugins[plugin_id]
        plugin.enabled = True
        plugin.on_enable()
        self._enabled_plugins.add(plugin_id)
        logger.info(f"Enabled plugin: {plugin_id}")
        return True

    def disable(self, plugin_id: str) -> bool:
        """
        禁用插件

        Args:
            plugin_id: 插件 ID

        Returns:
            是否成功禁用
        """
        if plugin_id not in self._plugins:
            logger.error(f"Cannot disable plugin {plugin_id}: not found")
            return False

        if plugin_id not in self._enabled_plugins:
            logger.info(f"Plugin {plugin_id} already disabled")
            return True

        plugin = self._plugins[plugin_id]
        plugin.on_disable()
        plugin.enabled = False
        self._enabled_plugins.remove(plugin_id)
        logger.info(f"Disabled plugin: {plugin_id}")
        return True

    def get_plugin(self, plugin_id: str) -> Plugin | None:
        """获取插件实例"""
        return self._plugins.get(plugin_id)

    def get_plugin_interface(self, plugin_id: str) -> PluginInterface | None:
        """获取插件接口定义"""
        return self._plugin_interfaces.get(plugin_id)

    def set_plugin_interface(self, plugin_id: str, interface: PluginInterface) -> None:
        """设置插件接口定义"""
        self._plugin_interfaces[plugin_id] = interface

    def load_plugin_from_module(self, module_path: str, class_name: str = "Plugin") -> Plugin | None:
        """
        从模块导入插件

        Args:
            module_path: 模块路径，如 app.plugins.example.plugin
            class_name: 插件类名

        Returns:
            插件实例
        """
        try:
            module = importlib.import_module(module_path)
            plugin_class = getattr(module, class_name)
            return plugin_class()
        except ImportError as e:
            logger.error(f"Failed to import plugin from {module_path}: {e}")
            return None
        except AttributeError as e:
            logger.error(f"Plugin class {class_name} not found in {module_path}: {e}")
            return None

    def load_enabled_plugins(self, app: FastAPI) -> None:
        """
        加载并注册所有已启用的插件到 FastAPI 应用

        Args:
            app: FastAPI 应用实例
        """
        for plugin_id in self._enabled_plugins:
            plugin = self._plugins.get(plugin_id)
            if plugin:
                try:
                    plugin.register(app)
                    logger.info(f"Loaded plugin {plugin_id} into FastAPI app")
                except Exception as e:
                    logger.error(f"Failed to load plugin {plugin_id}: {e}", exc_info=True)

    def get_plugins_info(self) -> list[dict]:
        """获取所有插件的信息"""
        result = []
        for plugin_id, plugin in self._plugins.items():
            result.append({
                "id": plugin.id,
                "name": plugin.name,
                "version": plugin.version,
                "description": plugin.description,
                "enabled": plugin.enabled,
                "api_prefix": plugin.get_api_prefix(),
            })
        return result

    @classmethod
    def get_instance(cls) -> "PluginManager":
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance


# 全局实例访问函数
def get_plugin_manager() -> PluginManager:
    """获取插件管理器单例"""
    return PluginManager.get_instance()
