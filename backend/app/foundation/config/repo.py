"""系统配置数据访问层

提供配置的数据库操作方法。
"""
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ConflictError
from app.models.config import SystemConfig


class ConfigRepository:
    """配置数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get(self, group_key: str, config_key: str) -> Optional[SystemConfig]:
        """获取单个配置

        Args:
            group_key: 分组键
            config_key: 配置键

        Returns:
            SystemConfig 或 None
        """
        result = self.db.execute(
            select(SystemConfig).where(
                SystemConfig.group_key == group_key,
                SystemConfig.config_key == config_key
            )
        )
        return result.scalar_one_or_none()

    def get_by_id(self, config_id: int) -> SystemConfig:
        """根据 ID 获取配置

        Args:
            config_id: 配置ID

        Returns:
            SystemConfig

        Raises:
            NotFoundError: 配置不存在
        """
        result = self.db.execute(
            select(SystemConfig).where(SystemConfig.id == config_id)
        )
        config = result.scalar_one_or_none()
        if not config:
            raise NotFoundError(f"配置 ID {config_id} 不存在")
        return config

    def get_by_group(self, group_key: str) -> List[SystemConfig]:
        """获取指定分组的的所有配置

        Args:
            group_key: 分组键

        Returns:
            SystemConfig 列表
        """
        result = self.db.execute(
            select(SystemConfig).where(SystemConfig.group_key == group_key)
        )
        return list(result.scalars().all())

    def get_public_configs(self) -> List[SystemConfig]:
        """获取所有公开配置（客户端可读）

        Returns:
            公开的 SystemConfig 列表
        """
        result = self.db.execute(
            select(SystemConfig).where(SystemConfig.is_public == True)
        )
        return list(result.scalars().all())

    def get_all_groups(self) -> List[str]:
        """获取所有配置分组

        Returns:
            分组键列表
        """
        result = self.db.execute(
            select(SystemConfig.group_key).distinct()
        )
        return [row[0] for row in result.all()]

    def create(
        self,
        group_key: str,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
        is_encrypted: bool = False,
        is_public: bool = False,
    ) -> SystemConfig:
        """创建配置

        Args:
            group_key: 分组键
            config_key: 配置键
            config_value: 配置值
            description: 配置描述
            is_encrypted: 是否加密
            is_public: 是否公开

        Returns:
            创建的 SystemConfig

        Raises:
            ConflictError: 配置已存在
        """
        # 检查是否已存在
        existing = self.get(group_key, config_key)
        if existing:
            raise ConflictError(f"配置 {group_key}:{config_key} 已存在")

        config = SystemConfig(
            group_key=group_key,
            config_key=config_key,
            config_value=config_value,
            description=description,
            is_encrypted=is_encrypted,
            is_public=is_public,
        )
        self.db.add(config)
        self.db.flush()
        self.db.refresh(config)
        return config

    def update(
        self,
        group_key: str,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
        is_encrypted: Optional[bool] = None,
        is_public: Optional[bool] = None,
    ) -> SystemConfig:
        """更新配置

        Args:
            group_key: 分组键
            config_key: 配置键
            config_value: 配置值
            description: 配置描述
            is_encrypted: 是否加密
            is_public: 是否公开

        Returns:
            更新的 SystemConfig

        Raises:
            NotFoundError: 配置不存在
        """
        config = self.get(group_key, config_key)
        if not config:
            raise NotFoundError(f"配置 {group_key}:{config_key} 不存在")

        if config_value is not None:
            config.config_value = config_value
        if description is not None:
            config.description = description
        if is_encrypted is not None:
            config.is_encrypted = is_encrypted
        if is_public is not None:
            config.is_public = is_public

        self.db.flush()
        self.db.refresh(config)
        return config

    def delete(self, group_key: str, config_key: str) -> bool:
        """删除配置

        Args:
            group_key: 分组键
            config_key: 配置键

        Returns:
            True 删除成功

        Raises:
            NotFoundError: 配置不存在
        """
        config = self.get(group_key, config_key)
        if not config:
            raise NotFoundError(f"配置 {group_key}:{config_key} 不存在")

        self.db.delete(config)
        self.db.flush()
        return True

    def create_or_update(
        self,
        group_key: str,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
        is_encrypted: bool = False,
        is_public: bool = False,
    ) -> SystemConfig:
        """创建或更新配置

        如果配置已存在则更新，不存在则创建。

        Args:
            group_key: 分组键
            config_key: 配置键
            config_value: 配置值
            description: 配置描述
            is_encrypted: 是否加密
            is_public: 是否公开

        Returns:
            SystemConfig 对象
        """
        existing = self.get(group_key, config_key)
        if existing:
            return self.update(
                group_key=group_key,
                config_key=config_key,
                config_value=config_value,
                description=description,
                is_encrypted=is_encrypted,
                is_public=is_public,
            )
        return self.create(
            group_key=group_key,
            config_key=config_key,
            config_value=config_value,
            description=description,
            is_encrypted=is_encrypted,
            is_public=is_public,
        )

    def list_all(self, skip: int = 0, limit: int = 100) -> List[SystemConfig]:
        """获取所有配置（分页）

        Args:
            skip: 跳过数量
            limit: 返回数量

        Returns:
            SystemConfig 列表
        """
        result = self.db.execute(
            select(SystemConfig).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    def count(self) -> int:
        """获取配置总数

        Returns:
            配置数量
        """
        from sqlalchemy import func
        result = self.db.execute(
            select(func.count(SystemConfig.id))
        )
        return result.scalar() or 0
