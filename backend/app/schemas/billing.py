"""账单 Schema"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


# ---------- 余额 ----------

class BalanceResponse(BaseModel):
    """余额响应"""
    balance: float
    user_id: int


# ---------- 充值 ----------

class RechargeRequest(BaseModel):
    """充值请求"""
    amount: float  # 人民币金额


class RechargeResponse(BaseModel):
    """充值响应"""
    balance: float
    coins: float
    transaction_id: str


# ---------- 划拨 ----------

class TransferRequest(BaseModel):
    """划拨请求"""
    target_user_id: int
    amount: float


class TransferResponse(BaseModel):
    """划拨响应"""
    success: bool
    balance: float
    transaction_id: str


# ---------- 消费 ----------

class ConsumeRequest(BaseModel):
    """消费请求"""
    amount: float
    description: str
    feature: str


class ConsumeResponse(BaseModel):
    """消费响应"""
    success: bool
    balance: float
    transaction_id: str


# ---------- 交易记录 ----------

class TransactionRecord(BaseModel):
    """交易记录"""
    id: str
    type: str
    amount: float
    balance_after: float
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    """交易记录列表响应"""
    records: List[TransactionRecord]
    total: int
    page: int
    page_size: int


# ---------- 用户列表（Admin划拨用） ----------

class BillingUserItem(BaseModel):
    """用户项（带余额）"""
    id: int
    username: str
    role: str
    balance: float


class BillingUserListResponse(BaseModel):
    """用户列表响应"""
    users: List[BillingUserItem]
    total: int
    page: int
    page_size: int
