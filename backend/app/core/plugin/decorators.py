"""插件装饰器"""
from functools import wraps
from typing import Callable, Type

from .base import Plugin
from .manager import get_plugin_manager


def register_plugin(cls: Type[Plugin]) -> Type[Plugin]:
    """
    插件注册装饰器

    使用方式：
        @register_plugin
        class MyPlugin(Plugin):
            ...

    装饰后会自动将插件类注册到插件管理器
    """
    manager = get_plugin_manager()
    manager.register(cls())
    return cls


def plugin_enabled(plugin_id: str) -> Callable:
    """
    检查插件是否启用的装饰器

    使用方式：
        @plugin_enabled("my_plugin")
        async def my_endpoint():
            ...

    如果插件未启用，装饰的函数不会被注册
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            manager = get_plugin_manager()
            if plugin_id not in manager.enabled_plugins:
                raise RuntimeError(f"Plugin {plugin_id} is not enabled")
            return await func(*args, **kwargs)
        return wrapper
    return decorator
