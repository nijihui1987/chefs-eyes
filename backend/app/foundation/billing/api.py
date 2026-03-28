"""账务 API - 基础账务系统"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, Path
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.foundation.billing.schema import (
    BalanceResponse,
    RechargeRequest,
    RechargeResponse,
    ConsumeRequest,
    ConsumeResponse,
    TransactionListResponse,
    RefundRequest,
    RefundResponse,
    UserBalanceListResponse,
    BalanceAdjustRequest,
    BalanceAdjustResponse,
)
from app.foundation.billing.service import BillingService


router = APIRouter(prefix="/billing", tags=["账务系统"])


@router.get("/balance", response_model=BalanceResponse)
async def get_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """查询当前用户余额"""
    service = BillingService(db)
    return service.get_balance_response(current_user.id)


@router.post("/recharge", response_model=RechargeResponse)
async def recharge(
    data: RechargeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """用户充值"""
    service = BillingService(db)
    return service.recharge(user_id=current_user.id, amount=data.amount)


@router.post("/consume", response_model=ConsumeResponse)
async def consume(
    data: ConsumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """消费扣费（供任务队列调用）

    任务完成后调用此接口扣费。
    余额不足时会抛出异常。
    """
    service = BillingService(db)
    return service.consume(
        user_id=current_user.id,
        amount=data.amount,
        task_id=data.task_id,
        description=data.description,
    )


@router.post("/refund", response_model=RefundResponse)
async def refund(
    data: RefundRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """退款（管理员或系统触发）"""
    service = BillingService(db)
    return service.refund(
        user_id=current_user.id,
        task_id=data.task_id,
        amount=data.amount,
        reason=data.reason,
    )


@router.get("/records", response_model=TransactionListResponse)
async def get_records(
    type: Optional[str] = Query(None, description="交易类型过滤：recharge, consume, refund"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取交易记录（分页）"""
    service = BillingService(db)
    return service.get_transaction_history(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        trans_type=type,
    )


# ==================== 管理员 API ====================

@router.get("/admin/users/balances", response_model=UserBalanceListResponse)
async def get_all_user_balances(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取所有用户余额列表（管理员专用）"""
    service = BillingService(db)
    return service.get_all_balances()


@router.post("/admin/users/balances/adjust", response_model=BalanceAdjustResponse)
async def adjust_user_balance(
    data: BalanceAdjustRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """调整指定用户余额（管理员专用）

    正数 amount 增加余额，负数 amount 减少余额。
    """
    service = BillingService(db)
    return service.adjust_balance(
        user_id=data.user_id,
        amount=data.amount,
        reason=data.reason,
    )


@router.get("/admin/users/balances/{user_id}", response_model=BalanceResponse)
async def get_user_balance_by_id(
    user_id: int = Path(..., description="用户ID"),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取指定用户余额（管理员专用）"""
    service = BillingService(db)
    return service.get_balance_response(user_id)
