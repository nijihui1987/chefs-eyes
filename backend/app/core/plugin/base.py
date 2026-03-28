"""插件基类定义"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from fastapi import FastAPI

if TYPE_CHECKING:
    from .manager import PluginManager


class Plugin(ABC):
    """插件基类，所有插件必须继承此类"""

    def __init__(self):
        self._enabled = False
        self._manager: "PluginManager | None" = None

    @property
    @abstractmethod
    def id(self) -> str:
        """插件唯一标识符"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """插件显示名称"""
        pass

    @property
    def description(self) -> str:
        """插件描述"""
        return ""

    @property
    def version(self) -> str:
        """插件版本"""
        return "1.0.0"

    @property
    def enabled(self) -> bool:
        """插件是否已启用"""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool):
        """设置插件启用状态"""
        self._enabled = value

    @property
    def manager(self) -> "PluginManager | None":
        """获取插件管理器引用"""
        return self._manager

    @manager.setter
    def manager(self, value: "PluginManager"):
        """设置插件管理器引用"""
        self._manager = value

    @abstractmethod
    def register(self, app: FastAPI) -> None:
        """
        注册插件到应用

        Args:
            app: FastAPI 应用实例
        """
        pass

    @abstractmethod
    def unregister(self) -> None:
        """取消注册插件，清理资源"""
        pass

    def on_enable(self) -> None:
        """插件启用时的回调"""
        pass

    def on_disable(self) -> None:
        """插件禁用时的回调"""
        pass

    def get_api_prefix(self) -> str:
        """获取插件 API 路由前缀"""
        return f"/api/plugins/{self.id}"

    def get_static_path(self) -> str | None:
        """获取插件静态文件路径，如果有的话"""
        return None

    def get_frontend_routes(self) -> list[dict]:
        """获取插件的前端路由配置"""
        return []
