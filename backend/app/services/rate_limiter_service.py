"""防恶意提交服务"""
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional

from app.models.config import ConfigGroup


@dataclass
class AttemptRecord:
    """尝试记录"""
    count: int = 0
    first_attempt: float = 0
    blocked_until: Optional[float] = None


@dataclass
class RateLimitConfig:
    """速率限制配置"""
    window_seconds: int = 5 * 60  # 5分钟窗口
    max_attempts: int = 3        # 最大尝试次数
    block_seconds: int = 15 * 60 # 停用15分钟


class RateLimiterService:
    """防恶意提交限流服务

    规则：5分钟内3次错误后停用15分钟

    配置项（可通过管理员API修改）：
    - rate_limit:window_seconds: 时间窗口（秒）
    - rate_limit:max_attempts: 最大尝试次数
    - rate_limit:block_seconds: 阻止时间（秒）
    """

    # 类级别存储，所有实例共享
    _records: dict[int, AttemptRecord] = defaultdict(AttemptRecord)

    # 配置缓存
    _config_cache: Optional[RateLimitConfig] = None
    _config_cache_time: float = 0
    _config_cache_ttl: float = 60  # 缓存60秒

    # 默认配置
    DEFAULT_WINDOW_SECONDS = 5 * 60   # 5分钟
    DEFAULT_MAX_ATTEMPTS = 3          # 3次
    DEFAULT_BLOCK_SECONDS = 15 * 60  # 15分钟

    def _get_config(self, db=None) -> RateLimitConfig:
        """
        获取速率限制配置（带缓存）

        Args:
            db: 数据库会话，如果传入则强制刷新缓存

        Returns:
            RateLimitConfig: 配置对象
        """
        current_time = time.time()

        # 检查缓存是否有效
        if self._config_cache is not None:
            if db is None and (current_time - self._config_cache_time) < self._config_cache_ttl:
                return self._config_cache

        # 从数据库加载配置
        config = RateLimitConfig(
            window_seconds=self.DEFAULT_WINDOW_SECONDS,
            max_attempts=self.DEFAULT_MAX_ATTEMPTS,
            block_seconds=self.DEFAULT_BLOCK_SECONDS,
        )

        if db is not None:
            try:
                from app.services.config_service import ConfigService
                service = ConfigService(db)

                # 读取时间窗口配置
                window_config = service.get_config(ConfigGroup.RATE_LIMIT, "window_seconds")
                if window_config and window_config.get("config_value"):
                    config.window_seconds = int(window_config["config_value"])

                # 读取最大尝试次数
                attempts_config = service.get_config(ConfigGroup.RATE_LIMIT, "max_attempts")
                if attempts_config and attempts_config.get("config_value"):
                    config.max_attempts = int(attempts_config["config_value"])

                # 读取阻止时间
                block_config = service.get_config(ConfigGroup.RATE_LIMIT, "block_seconds")
                if block_config and block_config.get("config_value"):
                    config.block_seconds = int(block_config["config_value"])

            except Exception:
                # 如果读取失败，使用默认值
                pass

        # 更新缓存
        self._config_cache = config
        self._config_cache_time = current_time

        return config

    def invalidate_cache(self) -> None:
        """清除配置缓存，下次调用时会重新加载"""
        self._config_cache = None
        self._config_cache_time = 0

    def is_blocked(self, user_id: int, db=None) -> tuple[bool, int]:
        """
        检查用户是否被阻止

        Args:
            user_id: 用户ID
            db: 数据库会话（可选）

        Returns:
            tuple: (是否被阻止, 剩余阻止时间秒数)
        """
        config = self._get_config(db)
        record = self._records[user_id]

        if record.blocked_until is None:
            return False, 0

        current_time = time.time()
        if current_time >= record.blocked_until:
            # 阻止已过期，清除记录
            self._records[user_id] = AttemptRecord()
            return False, 0

        remaining = int(record.blocked_until - current_time)
        return True, remaining

    def record_failure(self, user_id: int, db=None) -> tuple[bool, int]:
        """
        记录一次失败

        Args:
            user_id: 用户ID
            db: 数据库会话（可选）

        Returns:
            tuple: (是否被阻止, 剩余阻止时间秒数)
        """
        config = self._get_config(db)
        current_time = time.time()
        record = self._records[user_id]

        # 如果用户在阻止期内，不增加计数
        if record.blocked_until is not None and current_time < record.blocked_until:
            return True, int(record.blocked_until - current_time)

        # 检查是否在窗口期内
        if record.first_attempt == 0 or (current_time - record.first_attempt) > config.window_seconds:
            # 新窗口
            record.count = 1
            record.first_attempt = current_time
        else:
            # 窗口内，增加计数
            record.count += 1

        # 检查是否超过最大尝试次数
        if record.count >= config.max_attempts:
            record.blocked_until = current_time + config.block_seconds
            return True, config.block_seconds

        return False, 0

    def record_success(self, user_id: int, db=None) -> None:
        """
        记录成功，清除记录

        Args:
            user_id: 用户ID
            db: 数据库会话（可选）
        """
        if user_id in self._records:
            del self._records[user_id]

    def get_remaining_attempts(self, user_id: int, db=None) -> int:
        """
        获取剩余尝试次数

        Args:
            user_id: 用户ID
            db: 数据库会话（可选）

        Returns:
            int: 剩余尝试次数
        """
        config = self._get_config(db)
        record = self._records[user_id]
        current_time = time.time()

        # 如果已过期或不在阻止期内
        if record.blocked_until is not None and current_time < record.blocked_until:
            return 0

        # 如果超出窗口期
        if record.first_attempt == 0 or (current_time - record.first_attempt) > config.window_seconds:
            return config.max_attempts

        return max(0, config.max_attempts - record.count)

    def get_config_value(self, db) -> dict:
        """
        获取当前配置值（用于管理界面显示）

        Args:
            db: 数据库会话

        Returns:
            dict: 当前生效的配置
        """
        config = self._get_config(db)
        return {
            "window_seconds": config.window_seconds,
            "max_attempts": config.max_attempts,
            "block_seconds": config.block_seconds,
        }


# 全局单例
rate_limiter = RateLimiterService()