"""账务系统模块

提供用户余额管理、充值、消费、退款等功能。
与任务队列深度整合，支持任务级别的消费追踪。
"""

from app.models import UserBalance, Transaction, TransactionType
from app.foundation.billing.schema import (
    BalanceResponse,
    RechargeRequest,
    RechargeResponse,
    ConsumeRequest,
    ConsumeResponse,
    TransactionResponse,
    TransactionListResponse,
    RefundRequest,
    RefundResponse,
)
from app.foundation.billing.repo import BillingRepository
from app.foundation.billing.service import BillingService, InsufficientBalanceError
from app.foundation.billing.api import router as billing_router

__all__ = [
    # 模型
    "UserBalance",
    "Transaction",
    "TransactionType",
    # Schema
    "BalanceResponse",
    "RechargeRequest",
    "RechargeResponse",
    "ConsumeRequest",
    "ConsumeResponse",
    "TransactionResponse",
    "TransactionListResponse",
    "RefundRequest",
    "RefundResponse",
    # Repository
    "BillingRepository",
    # Service
    "BillingService",
    "InsufficientBalanceError",
    # API
    "billing_router",
]
