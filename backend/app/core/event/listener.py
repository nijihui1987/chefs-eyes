"""事件监听器"""
import functools
import logging
from typing import Any, Callable, Optional, Type

from .base import Event
from .types import SystemConfigChangedEvent

logger = logging.getLogger(__name__)


class EventListener:
    """事件监听器管理器

    用于注册和管理事件处理函数。
    """

    def __init__(self):
        self._handlers = {}

    def register(
        self,
        event_type: Type[Event],
        handler: Callable[[Event], None],
        filter_func: Optional[Callable[[Event], bool]] = None,
    ) -> None:
        """注册事件处理器

        Args:
            event_type: 事件类型类
            handler: 处理函数
            filter_func: 可选的过滤函数
        """
        from .bus import get_event_bus

        event_name = event_type.__name__
        self._handlers[event_name] = handler

        get_event_bus().subscribe(event_name, handler, filter_func)
        logger.debug(f"Registered handler for event: {event_name}")

    def register_async(
        self,
        event_type: Type[Event],
        handler: Callable[[Event], None],
        filter_func: Optional[Callable[[Event], bool]] = None,
    ) -> None:
        """注册异步事件处理器

        Args:
            event_type: 事件类型类
            handler: 异步处理函数
            filter_func: 可选的过滤函数
        """
        from .bus import get_event_bus

        event_name = event_type.__name__
        self._handlers[event_name] = handler

        get_event_bus().subscribe_async(event_name, handler, filter_func)
        logger.debug(f"Registered async handler for event: {event_name}")

    def unregister(self, event_type: Type[Event]) -> None:
        """取消注册

        Args:
            event_type: 事件类型类
        """
        from .bus import get_event_bus

        event_name = event_type.__name__
        handler = self._handlers.pop(event_name, None)
        if handler:
            get_event_bus().unsubscribe(event_name, handler)
            logger.debug(f"Unregistered handler for event: {event_name}")


# 全局监听器实例
_listener: Optional[EventListener] = None


def get_listener() -> EventListener:
    """获取全局监听器实例"""
    global _listener
    if _listener is None:
        _listener = EventListener()
    return _listener


def event_handler(
    event_type: Type[Event],
    filter_func: Optional[Callable[[Event], bool]] = None,
    async_handler: bool = False,
) -> Callable:
    """事件处理装饰器

    用于方便地注册事件处理函数。

    Args:
        event_type: 事件类型类
        filter_func: 可选的过滤函数
        async_handler: 是否为异步处理

    Example:
        @event_handler(TaskCreatedEvent)
        def handle_task_created(event: TaskCreatedEvent):
            print(f"Task created: {event.data}")

        @event_handler(TaskStatusChangedEvent, async_handler=True)
        async def handle_status_changed(event: TaskStatusChangedEvent):
            await send_notification(event)
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            return await func(*args, **kwargs)

        listener = get_listener()
        if async_handler or asyncio.iscoroutinefunction(func):
            listener.register_async(event_type, func, filter_func)
        else:
            listener.register(event_type, func, filter_func)

        return async_wrapper if (async_handler or asyncio.iscoroutinefunction(func)) else sync_wrapper

    return decorator


# 需要导入 asyncio
import asyncio
from datetime import datetime


# ============== 配置变更审计监听器 ==============

# 需要审计的配置分组
AUDIT_CONFIG_GROUPS = {"announcement", "business", "feature_global", "system"}

# 敏感配置键关键词（部分匹配即脱敏）
SENSITIVE_KEYWORDS = {"password", "secret", "token", "api_key", "key", "credential", "auth"}


def _mask_sensitive_value(key: str, value: Any) -> Any:
    """对敏感配置值进行脱敏处理

    Args:
        key: 配置键名
        value: 配置值

    Returns:
        脱敏后的值
    """
    key_lower = key.lower()
    if any(kw in key_lower for kw in SENSITIVE_KEYWORDS):
        if isinstance(value, str) and value:
            return "********"
        return "********"
    return value


def _should_audit_config(config_key: str) -> bool:
    """判断该配置是否应该被审计

    Args:
        config_key: 配置键，格式为 "group:key"

    Returns:
        是否应该审计
    """
    if ":" not in config_key:
        return False
    group, _ = config_key.split(":", 1)
    return group in AUDIT_CONFIG_GROUPS


@event_handler(SystemConfigChangedEvent)
def handle_config_change_audit(event: SystemConfigChangedEvent) -> None:
    """配置变更审计监听器

    记录配置变更日志，包含：
    - 配置键 (group:key)
    - 操作人 ID
    - 旧值和新值（敏感值已脱敏）
    - 时间戳

    Args:
        event: 系统配置变更事件
    """
    config_key = event.config_key
    operator_id = event.operator_id
    old_value = event.old_value
    new_value = event.new_value
    timestamp = datetime.now().isoformat()

    # 只审计指定的分组
    if not _should_audit_config(config_key):
        return

    # 对敏感值进行脱敏
    masked_old = _mask_sensitive_value(config_key, old_value)
    masked_new = _mask_sensitive_value(config_key, new_value)

    logger.info(
        f"[CONFIG_AUDIT] timestamp={timestamp} | "
        f"config_key={config_key} | "
        f"operator_id={operator_id} | "
        f"old_value={masked_old} | "
        f"new_value={masked_new}"
    )