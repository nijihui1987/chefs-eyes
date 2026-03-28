"""预定义事件类型

包含系统中使用的所有事件类型定义。
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional

from .base import Event


# ============== 任务相关事件 ==============


@dataclass
class TaskCreatedEvent(Event):
    """任务创建事件

    当新任务被创建时触发。

    Attributes:
        task_id: 任务ID
        task_type: 任务类型（如 'masterpiece', 'video', 'hd'）
        user_id: 用户ID
    """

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
    """任务状态变更事件

    当任务状态发生变化时触发。

    Attributes:
        task_id: 任务ID
        old_status: 旧状态
        new_status: 新状态
        user_id: 用户ID
    """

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
    """任务完成事件

    当任务成功完成时触发。

    Attributes:
        task_id: 任务ID
        task_type: 任务类型
        result: 任务结果数据
        user_id: 用户ID
    """

    task_id: str = ""
    task_type: str = ""
    result: Dict[str, Any] = field(default_factory=dict)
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
class TaskFailedEvent(Event):
    """任务失败事件

    当任务执行失败时触发。

    Attributes:
        task_id: 任务ID
        task_type: 任务类型
        error: 错误信息
        user_id: 用户ID
    """

    task_id: str = ""
    task_type: str = ""
    error: str = ""
    user_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "error": self.error,
            "user_id": self.user_id,
        }


# ============== 账务相关事件 ==============


@dataclass
class BillingDeductedEvent(Event):
    """扣费事件

    当用户账户被扣费时触发。

    Attributes:
        user_id: 用户ID
        amount: 扣费金额
        balance_before: 扣费前余额
        balance_after: 扣费后余额
        reason: 扣费原因
        task_id: 关联任务ID
    """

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


@dataclass
class BillingRechargedEvent(Event):
    """充值事件

    当用户账户充值时触发。

    Attributes:
        user_id: 用户ID
        amount: 充值金额
        balance_before: 充值前余额
        balance_after: 充值后余额
        payment_method: 支付方式
    """

    user_id: str = ""
    amount: float = 0.0
    balance_before: float = 0.0
    balance_after: float = 0.0
    payment_method: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "user_id": self.user_id,
            "amount": self.amount,
            "balance_before": self.balance_before,
            "balance_after": self.balance_after,
            "payment_method": self.payment_method,
        }


# ============== 系统相关事件 ==============


@dataclass
class SystemConfigChangedEvent(Event):
    """系统配置变更事件

    当系统配置被修改时触发。

    Attributes:
        config_key: 配置键
        old_value: 旧值
        new_value: 新值
        operator_id: 操作者ID
    """

    config_key: str = ""
    old_value: Any = None
    new_value: Any = None
    operator_id: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "config_key": self.config_key,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "operator_id": self.operator_id,
        }


@dataclass
class UserLoggedInEvent(Event):
    """用户登录事件

    当用户成功登录时触发。

    Attributes:
        user_id: 用户ID
        username: 用户名
        ip_address: IP地址
    """

    user_id: str = ""
    username: str = ""
    ip_address: str = ""

    def __post_init__(self):
        super().__post_init__()
        self.data = {
            "user_id": self.user_id,
            "username": self.username,
            "ip_address": self.ip_address,
        }


# 事件类型名称常量
EVENT_TASK_CREATED = "TaskCreatedEvent"
EVENT_TASK_STATUS_CHANGED = "TaskStatusChangedEvent"
EVENT_TASK_COMPLETED = "TaskCompletedEvent"
EVENT_TASK_FAILED = "TaskFailedEvent"
EVENT_BILLING_DEDUCTED = "BillingDeductedEvent"
EVENT_BILLING_RECHARGED = "BillingRechargedEvent"
EVENT_SYSTEM_CONFIG_CHANGED = "SystemConfigChangedEvent"
EVENT_USER_LOGGED_IN = "UserLoggedInEvent"