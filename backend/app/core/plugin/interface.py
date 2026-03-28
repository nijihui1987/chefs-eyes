"""插件接口定义"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PluginMetadata:
    """插件元数据"""
    id: str
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    homepage: str = ""
    dependencies: list[str] = field(default_factory=list)


@dataclass
class PluginAPI:
    """插件提供的 API 路由配置"""
    prefix: str  # 路由前缀，如 /api/plugins/{plugin_id}
    routes: list[dict] = field(default_factory=list)  # 路由配置列表


@dataclass
class PluginConfig:
    """插件配置项定义"""
    key: str
    name: str
    type: str  # string, number, boolean, select, secret
    default: Any = None
    description: str = ""
    options: list[dict] = field(default_factory=list)  # for select type


@dataclass
class PluginInterface:
    """
    插件接口定义

    插件必须提供完整的接口描述，供系统进行注册和配置
    """
    metadata: PluginMetadata
    api: PluginAPI
    config: list[PluginConfig] = field(default_factory=list)
    frontend_routes: list[dict] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "metadata": {
                "id": self.metadata.id,
                "name": self.metadata.name,
                "version": self.metadata.version,
                "description": self.metadata.description,
                "author": self.metadata.author,
                "homepage": self.metadata.homepage,
                "dependencies": self.metadata.dependencies,
            },
            "api": {
                "prefix": self.api.prefix,
                "routes": self.api.routes,
            },
            "config": [
                {
                    "key": c.key,
                    "name": c.name,
                    "type": c.type,
                    "default": c.default,
                    "description": c.description,
                    "options": c.options,
                }
                for c in self.config
            ],
            "frontend_routes": self.frontend_routes,
            "permissions": self.permissions,
        }
