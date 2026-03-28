"""事件总线"""
import asyncio
import logging
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict, List, Optional, Set, Union

from .base import Event

logger = logging.getLogger(__name__)


class EventBus:
    """事件总线

    实现发布/订阅模式，支持同步和异步事件处理。

    特性：
    - 发布/订阅模式
    - 支持同步/异步处理
    - 事件过滤
    - 多个监听器订阅同一事件
    - 事件处理失败不影响主流程
    """

    def __init__(self, max_workers: int = 10):
        """初始化事件总线

        Args:
            max_workers: 异步处理的最大线程数
        """
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._async_subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._filters: Dict[str, Callable[[Event], bool]] = {}
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._global_filters: List[Callable[[Event], bool]] = []

    def subscribe(
        self,
        event_type: str,
        handler: Callable[[Event], Any],
        filter_func: Optional[Callable[[Event], bool]] = None,
    ) -> None:
        """订阅事件

        Args:
            event_type: 事件类型名称
            handler: 事件处理函数
            filter_func: 可选的过滤函数，返回True时才处理事件
        """
        self._subscribers[event_type].append(handler)
        if filter_func:
            self._filters[event_type] = filter_func
        logger.debug(f"Subscribed handler for event: {event_type}")

    def subscribe_async(
        self,
        event_type: str,
        handler: Callable[[Event], Any],
        filter_func: Optional[Callable[[Event], bool]] = None,
    ) -> None:
        """订阅异步事件

        Args:
            event_type: 事件类型名称
            handler: 异步事件处理函数
            filter_func: 可选的过滤函数
        """
        self._async_subscribers[event_type].append(handler)
        if filter_func:
            self._filters[event_type] = filter_func
        logger.debug(f"Subscribed async handler for event: {event_type}")

    def unsubscribe(self, event_type: str, handler: Callable[[Event], Any]) -> None:
        """取消订阅

        Args:
            event_type: 事件类型名称
            handler: 要移除的处理函数
        """
        if event_type in self._subscribers:
            try:
                self._subscribers[event_type].remove(handler)
                logger.debug(f"Unsubscribed handler for event: {event_type}")
            except ValueError:
                pass

    def add_global_filter(self, filter_func: Callable[[Event], bool]) -> None:
        """添加全局过滤器

        Args:
            filter_func: 全局过滤函数，返回False时跳过该事件
        """
        self._global_filters.append(filter_func)

    def publish(self, event: Event) -> None:
        """发布事件（同步处理）

        Args:
            event: 要发布的事件对象
        """
        event_name = event.name

        # 检查全局过滤器
        for global_filter in self._global_filters:
            try:
                if not global_filter(event):
                    logger.debug(f"Event {event_name} filtered by global filter")
                    return
            except Exception as e:
                logger.warning(f"Global filter error: {e}")

        # 检查事件特定过滤器
        if event_name in self._filters:
            try:
                if not self._filters[event_name](event):
                    logger.debug(f"Event {event_name} filtered by event filter")
                    return
            except Exception as e:
                logger.warning(f"Event filter error: {e}")

        # 获取同步订阅者
        handlers = self._subscribers.get(event_name, [])

        for handler in handlers:
            try:
                result = handler(event)
                # 如果返回协程，在新事件循环中运行
                if asyncio.iscoroutine(result):
                    try:
                        loop = asyncio.get_event_loop()
                        if loop.is_running():
                            asyncio.create_task(result)
                        else:
                            loop.run_until_complete(result)
                    except RuntimeError:
                        # 没有事件循环，创建一个
                        asyncio.run(result)
            except Exception as e:
                # 事件处理失败不影响主流程
                logger.error(f"Event handler error for {event_name}: {e}", exc_info=True)

        # 处理异步订阅者
        async_handlers = self._async_subscribers.get(event_name, [])
        for handler in async_handlers:
            try:
                result = handler(event)
                if asyncio.iscoroutine(result):
                    try:
                        loop = asyncio.get_event_loop()
                        if loop.is_running():
                            asyncio.create_task(result)
                        else:
                            asyncio.run(result)
                    except RuntimeError:
                        asyncio.run(result)
            except Exception as e:
                logger.error(f"Async event handler error for {event_name}: {e}", exc_info=True)

    async def publish_async(self, event: Event) -> None:
        """发布事件（异步处理）

        Args:
            event: 要发布的事件对象
        """
        event_name = event.name

        # 检查全局过滤器
        for global_filter in self._global_filters:
            try:
                if not await global_filter(event):
                    logger.debug(f"Event {event_name} filtered by global filter")
                    return
            except Exception as e:
                logger.warning(f"Global filter error: {e}")

        # 检查事件特定过滤器
        if event_name in self._filters:
            try:
                if not self._filters[event_name](event):
                    logger.debug(f"Event {event_name} filtered by event filter")
                    return
            except Exception as e:
                logger.warning(f"Event filter error: {e}")

        # 获取订阅者
        handlers = self._subscribers.get(event_name, [])
        async_handlers = self._async_subscribers.get(event_name, [])

        # 收集所有任务
        tasks = []

        for handler in handlers:
            try:
                result = handler(event)
                if asyncio.iscoroutine(result):
                    tasks.append(result)
            except Exception as e:
                logger.error(f"Event handler error for {event_name}: {e}", exc_info=True)

        for handler in async_handlers:
            try:
                result = handler(event)
                if asyncio.iscoroutine(result):
                    tasks.append(result)
                elif asyncio.iscoroutinefunction(handler):
                    tasks.append(handler(event))
            except Exception as e:
                logger.error(f"Async event handler error for {event_name}: {e}", exc_info=True)

        # 并发执行所有任务
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def get_subscribers(self, event_type: str) -> List[Callable]:
        """获取指定事件类型的订阅者

        Args:
            event_type: 事件类型名称

        Returns:
            处理函数列表
        """
        return self._subscribers.get(event_type, []) + self._async_subscribers.get(event_type, [])

    def clear(self, event_type: Optional[str] = None) -> None:
        """清除订阅者

        Args:
            event_type: 如果指定，只清除该类型；否则清除所有
        """
        if event_type:
            self._subscribers.pop(event_type, None)
            self._async_subscribers.pop(event_type, None)
            self._filters.pop(event_type, None)
        else:
            self._subscribers.clear()
            self._async_subscribers.clear()
            self._filters.clear()
            self._global_filters.clear()

    def shutdown(self) -> None:
        """关闭事件总线，释放资源"""
        self._executor.shutdown(wait=True)


# 全局事件总线实例
_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """获取全局事件总线实例"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus


def publish_event(event: Event) -> None:
    """快捷函数：发布事件"""
    get_event_bus().publish(event)


async def publish_event_async(event: Event) -> None:
    """快捷函数：异步发布事件"""
    await get_event_bus().publish_async(event)