"""事件基类"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Event(ABC):
    """事件基类

    所有事件类型都应该继承此类。
    事件是单向通信，用于组件间解耦。
    """

    name: str = ""
    data: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = ""

    def __post_init__(self):
        if not self.name:
            self.name = self.__class__.__name__

    def to_dict(self) -> dict:
        """将事件转换为字典"""
        return {
            "name": self.name,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
        }


@dataclass
class TaskCreatedEvent(Event):
    """任务创建事件"""

    task_id: str = ""
    task_type: str = ""
    user_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "user_id": self.user_id,
        }


@dataclass
class TaskStatusChangedEvent(Event):
    """任务状态变更事件"""

    task_id: str = ""
    old_status: str = ""
    new_status: str = ""
    user_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "task_id": self.task_id,
            "old_status": self.old_status,
            "new_status": self.new_status,
            "user_id": self.user_id,
        }


@dataclass
class TaskCompletedEvent(Event):
    """任务完成事件"""

    task_id: str = ""
    task_type: str = ""
    result: dict = field(default_factory=dict)
    user_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "result": self.result,
            "user_id": self.user_id,
        }


@dataclass
class BillingDeductedEvent(Event):
    """扣费事件"""

    user_id: str = ""
    amount: float = 0.0
    balance_before: float = 0.0
    balance_after: float = 0.0
    reason: str = ""
    task_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "user_id": self.user_id,
            "amount": self.amount,
            "balance_before": self.balance_before,
            "balance_after": self.balance_after,
            "reason": self.reason,
            "task_id": self.task_id,
        }