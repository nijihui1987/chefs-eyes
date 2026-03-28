"""功能配置数据访问层

提供功能配置的数据库操作方法。
"""
from typing import List, Optional

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ConflictError
from app.infrastructure.feature.model import FeatureConfig


class FeatureRepository:
    """功能配置数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get(self, plugin_id: str, config_key: str) -> Optional[FeatureConfig]:
        """获取单个配置

        Args:
            plugin_id: 插件标识
            config_key: 配置键

        Returns:
            FeatureConfig 或 None
        """
        result = self.db.execute(
            select(FeatureConfig).where(
                FeatureConfig.plugin_id == plugin_id,
                FeatureConfig.config_key == config_key
            )
        )
        return result.scalar_one_or_none()

    def get_by_id(self, config_id: int) -> FeatureConfig:
        """根据 ID 获取配置

        Args:
            config_id: 配置ID

        Returns:
            FeatureConfig

        Raises:
            NotFoundError: 配置不存在
        """
        result = self.db.execute(
            select(FeatureConfig).where(FeatureConfig.id == config_id)
        )
        config = result.scalar_one_or_none()
        if not config:
            raise NotFoundError(f"配置 ID {config_id} 不存在")
        return config

    def get_by_plugin(self, plugin_id: str) -> List[FeatureConfig]:
        """获取指定插件的所有配置

        Args:
            plugin_id: 插件标识

        Returns:
            FeatureConfig 列表
        """
        result = self.db.execute(
            select(FeatureConfig).where(FeatureConfig.plugin_id == plugin_id)
        )
        return list(result.scalars().all())

    def get_all_plugins(self) -> List[str]:
        """获取所有插件 ID

        Returns:
            插件 ID 列表
        """
        result = self.db.execute(
            select(FeatureConfig.plugin_id).distinct()
        )
        return [row[0] for row in result.all()]

    def create(
        self,
        plugin_id: str,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
    ) -> FeatureConfig:
        """创建配置

        Args:
            plugin_id: 插件标识
            config_key: 配置键
            config_value: 配置值
            description: 配置描述

        Returns:
            创建的 FeatureConfig

        Raises:
            ConflictError: 配置已存在
        """
        # 检查是否已存在
        existing = self.get(plugin_id, config_key)
        if existing:
            raise ConflictError(f"配置 {plugin_id}:{config_key} 已存在")

        config = FeatureConfig(
            plugin_id=plugin_id,
            config_key=config_key,
            config_value=config_value,
            description=description,
        )
        self.db.add(config)
        self.db.flush()
        self.db.refresh(config)
        return config

    def update(
        self,
        plugin_id: str,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
    ) -> FeatureConfig:
        """更新配置

        Args:
            plugin_id: 插件标识
            config_key: 配置键
            config_value: 配置值
            description: 配置描述

        Returns:
            更新的 FeatureConfig

        Raises:
            NotFoundError: 配置不存在
        """
        config = self.get(plugin_id, config_key)
        if not config:
            raise NotFoundError(f"配置 {plugin_id}:{config_key} 不存在")

        if config_value is not None:
            config.config_value = config_value
        if description is not None:
            config.description = description

        self.db.flush()
        self.db.refresh(config)
        return config

    def delete(self, plugin_id: str, config_key: str) -> bool:
        """删除配置

        Args:
            plugin_id: 插件标识
            config_key: 配置键

        Returns:
            True 删除成功

        Raises:
            NotFoundError: 配置不存在
        """
        config = self.get(plugin_id, config_key)
        if not config:
            raise NotFoundError(f"配置 {plugin_id}:{config_key} 不存在")

        self.db.delete(config)
        self.db.flush()
        return True

    def delete_by_plugin(self, plugin_id: str) -> int:
        """删除指定插件的所有配置

        Args:
            plugin_id: 插件标识

        Returns:
            删除的配置数量
        """
        configs = self.get_by_plugin(plugin_id)
        count = len(configs)
        for config in configs:
            self.db.delete(config)
        self.db.flush()
        return count

    def list_all(self, skip: int = 0, limit: int = 100) -> List[FeatureConfig]:
        """获取所有配置（分页）

        Args:
            skip: 跳过数量
            limit: 返回数量

        Returns:
            FeatureConfig 列表
        """
        result = self.db.execute(
            select(FeatureConfig).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    def count(self) -> int:
        """获取配置总数

        Returns:
            配置数量
        """
        result = self.db.execute(
            select(func.count(FeatureConfig.id))
        )
        return result.scalar() or 0