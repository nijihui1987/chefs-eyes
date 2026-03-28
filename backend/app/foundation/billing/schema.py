"""账单 Schema"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field


class BalanceResponse(BaseModel):
    """余额响应"""
    balance: Decimal
    user_id: int

    model_config = {"from_attributes": True}


class RechargeRequest(BaseModel):
    """充值请求"""
    amount: Decimal = Field(..., gt=0, description="充值金额")


class RechargeResponse(BaseModel):
    """充值响应"""
    transaction_id: str
    balance: Decimal
    amount: Decimal


class ConsumeRequest(BaseModel):
    """消费请求"""
    amount: Decimal = Field(..., gt=0, description="消费金额")
    task_id: str = Field(..., description="关联任务ID")
    description: str = Field(..., description="消费描述")


class ConsumeResponse(BaseModel):
    """消费响应"""
    transaction_id: str
    balance: Decimal
    success: bool = True


class TransactionResponse(BaseModel):
    """交易记录响应"""
    id: str
    user_id: int
    type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    description: Optional[str]
    task_id: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    """交易记录列表响应（分页）"""
    records: List[TransactionResponse]
    total: int
    page: int
    page_size: int


class RefundRequest(BaseModel):
    """退款请求"""
    task_id: str = Field(..., description="关联任务ID")
    amount: Decimal = Field(..., gt=0, description="退款金额")
    reason: str = Field(..., description="退款原因")


class RefundResponse(BaseModel):
    """退款响应"""
    transaction_id: str
    balance: Decimal
    success: bool = True
