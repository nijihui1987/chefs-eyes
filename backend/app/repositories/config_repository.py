"""配置 Repository"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ConflictError
from app.models.config import SystemConfig


class ConfigRepository:
    """配置数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, config_id: int) -> SystemConfig:
        """根据 ID 获取配置"""
        result = self.db.execute(
            select(SystemConfig).where(SystemConfig.id == config_id)
        )
        config = result.scalar_one_or_none()
        if not config:
            raise NotFoundError(f"配置 ID {config_id} 不存在")
        return config

    def get_by_group_and_key(self, group_key: str, config_key: str) -> SystemConfig | None:
        """根据分组和键获取配置"""
        result = self.db.execute(
            select(SystemConfig).where(
                SystemConfig.group_key == group_key,
                SystemConfig.config_key == config_key
            )
        )
        return result.scalar_one_or_none()

    def get_by_group(self, group_key: str) -> list[SystemConfig]:
        """根据分组获取所有配置"""
        result = self.db.execute(
            select(SystemConfig).where(SystemConfig.group_key == group_key)
        )
        return list(result.scalars().all())

    def get_all_groups(self) -> list[str]:
        """获取所有分组"""
        result = self.db.execute(
            select(SystemConfig.group_key).distinct()
        )
        return [row[0] for row in result.all()]

    def create(
        self,
        group_key: str,
        config_key: str,
        config_value: str | None = None,
        description: str | None = None,
        is_encrypted: bool = False,
    ) -> SystemConfig:
        """创建配置"""
        # 检查是否已存在
        existing = self.get_by_group_and_key(group_key, config_key)
        if existing:
            raise ConflictError(f"配置 {group_key}:{config_key} 已存在")

        config = SystemConfig(
            group_key=group_key,
            config_key=config_key,
            config_value=config_value,
            description=description,
            is_encrypted=is_encrypted,
        )
        self.db.add(config)
        self.db.flush()
        self.db.refresh(config)
        return config

    def update(
        self,
        config_id: int,
        config_value: str | None = None,
        description: str | None = None,
        is_encrypted: bool | None = None,
    ) -> SystemConfig:
        """更新配置"""
        config = self.get_by_id(config_id)

        if config_value is not None:
            config.config_value = config_value
        if description is not None:
            config.description = description
        if is_encrypted is not None:
            config.is_encrypted = is_encrypted

        self.db.flush()
        self.db.refresh(config)
        return config

    def delete(self, config_id: int) -> None:
        """删除配置"""
        config = self.get_by_id(config_id)
        self.db.delete(config)
        self.db.flush()

    def list(self, skip: int = 0, limit: int = 100) -> list[SystemConfig]:
        """获取配置列表"""
        result = self.db.execute(
            select(SystemConfig).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
