"""事件总线模块

提供事件驱动的解耦机制，支持发布/订阅模式。

主要组件：
- Event: 事件基类
- EventBus: 事件总线
- EventListener: 事件监听器
- 预定义事件类型

Example:
    from app.core.event import EventBus, TaskCreatedEvent, publish_event

    # 发布事件
    event = TaskCreatedEvent(task_id="123", task_type="masterpiece", user_id="user1")
    publish_event(event)

    # 使用装饰器订阅事件
    from app.core.event import event_handler

    @event_handler(TaskCreatedEvent)
    def handle_task_created(event: TaskCreatedEvent):
        print(f"Task {event.data['task_id']} created")
"""
from .base import (
    Event,
    TaskCompletedEvent,
    TaskCreatedEvent,
    TaskStatusChangedEvent,
)
from .bus import EventBus, get_event_bus, publish_event, publish_event_async
from .listener import EventListener, event_handler, get_listener
from .types import (
    BillingDeductedEvent,
    BillingRechargedEvent,
    SystemConfigChangedEvent,
    TaskFailedEvent,
    UserLoggedInEvent,
    EVENT_TASK_CREATED,
    EVENT_TASK_STATUS_CHANGED,
    EVENT_TASK_COMPLETED,
    EVENT_TASK_FAILED,
    EVENT_BILLING_DEDUCTED,
    EVENT_BILLING_RECHARGED,
    EVENT_SYSTEM_CONFIG_CHANGED,
    EVENT_USER_LOGGED_IN,
)

__all__ = [
    # 基类
    "Event",
    # 核心组件
    "EventBus",
    "get_event_bus",
    "EventListener",
    "get_listener",
    "publish_event",
    "publish_event_async",
    "event_handler",
    # 预定义事件
    "TaskCreatedEvent",
    "TaskStatusChangedEvent",
    "TaskCompletedEvent",
    "TaskFailedEvent",
    "BillingDeductedEvent",
    "BillingRechargedEvent",
    "SystemConfigChangedEvent",
    "UserLoggedInEvent",
    # 事件名称常量
    "EVENT_TASK_CREATED",
    "EVENT_TASK_STATUS_CHANGED",
    "EVENT_TASK_COMPLETED",
    "EVENT_TASK_FAILED",
    "EVENT_BILLING_DEDUCTED",
    "EVENT_BILLING_RECHARGED",
    "EVENT_SYSTEM_CONFIG_CHANGED",
    "EVENT_USER_LOGGED_IN",
]