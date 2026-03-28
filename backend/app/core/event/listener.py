"""事件监听器"""
import functools
import logging
from typing import Callable, Optional, Type

from .base import Event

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