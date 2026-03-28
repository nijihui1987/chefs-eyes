"""插件系统

插件管理器负责：
1. 扫描 - 发现 plugins/ 目录下的插件
2. 注册 - 将插件注册到系统
3. 生命周期 - 管理插件的加载/卸载
"""
from .base import Plugin
from .decorators import plugin_enabled, register_plugin
from .interface import PluginConfig, PluginInterface, PluginMetadata, PluginAPI
from .manager import PluginManager, get_plugin_manager

__all__ = [
    "Plugin",
    "PluginManager",
    "get_plugin_manager",
    "register_plugin",
    "plugin_enabled",
    "PluginMetadata",
    "PluginAPI",
    "PluginConfig",
    "PluginInterface",
]
