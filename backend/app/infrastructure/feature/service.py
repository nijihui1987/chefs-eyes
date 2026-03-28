"""功能配置服务层

提供功能配置的业务逻辑处理。
"""
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.infrastructure.feature.repo import FeatureRepository


class FeatureService:
    """功能配置服务"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = FeatureRepository(db)

    def get_config(
        self,
        plugin_id: str,
        key: str,
        default: Optional[str] = None,
    ) -> Optional[str]:
        """获取配置值

        Args:
            plugin_id: 插件标识
            key: 配置键
            default: 默认值

        Returns:
            配置值或默认值
        """
        config = self.repo.get(plugin_id, key)
        if not config:
            return default
        return config.config_value if config.config_value is not None else default

    def set_config(
        self,
        plugin_id: str,
        key: str,
        value: str,
        description: Optional[str] = None,
    ) -> Dict:
        """设置配置值（upsert）

        Args:
            plugin_id: 插件标识
            key: 配置键
            value: 配置值
            description: 配置描述

        Returns:
            配置信息字典
        """
        existing = self.repo.get(plugin_id, key)

        if existing:
            config = self.repo.update(
                plugin_id=plugin_id,
                config_key=key,
                config_value=value,
                description=description,
            )
        else:
            config = self.repo.create(
                plugin_id=plugin_id,
                config_key=key,
                config_value=value,
                description=description,
            )

        return {
            "id": config.id,
            "plugin_id": config.plugin_id,
            "config_key": config.config_key,
            "config_value": config.config_value,
            "description": config.description,
        }

    def get_plugin_configs(self, plugin_id: str) -> Dict[str, str]:
        """获取插件的所有配置

        Args:
            plugin_id: 插件标识

        Returns:
            配置键值对字典
        """
        configs = self.repo.get_by_plugin(plugin_id)
        return {
            config.config_key: config.config_value or ""
            for config in configs
        }

    def delete_config(self, plugin_id: str, key: str) -> bool:
        """删除配置

        Args:
            plugin_id: 插件标识
            key: 配置键

        Returns:
            True 删除成功
        """
        return self.repo.delete(plugin_id, key)

    def init_plugin_configs(
        self,
        plugin_id: str,
        configs_dict: Dict[str, tuple],
    ) -> None:
        """批量初始化插件配置

        Args:
            plugin_id: 插件标识
            configs_dict: 配置字典，格式为 {key: (value, description)}
        """
        for key, value_desc in configs_dict.items():
            if isinstance(value_desc, tuple) and len(value_desc) >= 2:
                value, description = value_desc[0], value_desc[1]
            else:
                value, description = value_desc, None

            existing = self.repo.get(plugin_id, key)
            if not existing:
                self.repo.create(
                    plugin_id=plugin_id,
                    config_key=key,
                    config_value=value,
                    description=description,
                )

    def get_all_plugin_ids(self) -> List[str]:
        """获取所有插件 ID

        Returns:
            插件 ID 列表
        """
        return self.repo.get_all_plugins()

    def list_all_configs(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[Dict], int]:
        """获取所有配置（分页）

        Args:
            skip: 跳过数量
            limit: 返回数量

        Returns:
            (配置列表, 总数)
        """
        configs = self.repo.list_all(skip=skip, limit=limit)
        total = self.repo.count()

        items = []
        for config in configs:
            items.append({
                "id": config.id,
                "plugin_id": config.plugin_id,
                "config_key": config.config_key,
                "config_value": config.config_value,
                "description": config.description,
                "created_at": config.created_at,
                "updated_at": config.updated_at,
            })

        return items, total