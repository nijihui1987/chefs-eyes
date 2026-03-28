"""账务 API - 代币预充值与消费体系"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.schemas.billing import (
    BalanceResponse,
    RechargeRequest,
    RechargeResponse,
    TransferRequest,
    TransferResponse,
    ConsumeRequest,
    ConsumeResponse,
    TransactionListResponse,
    BillingUserListResponse,
)
from app.services.balance_service import BalanceService


router = APIRouter(prefix="/billing", tags=["账务管理"])


@router.get("/balance", response_model=BalanceResponse)
async def get_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取当前用户余额"""
    service = BalanceService(db)
    return service.get_balance(current_user.id)


@router.post("/recharge", response_model=RechargeResponse)
async def recharge(
    data: RechargeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """用户充值（模拟）"""
    service = BalanceService(db)
    return service.recharge(current_user, data.amount)


@router.post("/transfer", response_model=TransferResponse)
async def transfer(
    data: TransferRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """代币划拨（Admin/VIP）"""
    service = BalanceService(db)
    return service.transfer(
        from_user=current_user,
        target_user_id=data.target_user_id,
        amount=data.amount,
    )


@router.post("/consume", response_model=ConsumeResponse)
async def consume(
    data: ConsumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """消费扣费（供AI功能调用）"""
    service = BalanceService(db)
    return service.consume(
        user_id=current_user.id,
        amount=data.amount,
        description=data.description,
        feature=data.feature,
    )


@router.get("/records", response_model=TransactionListResponse)
async def get_records(
    type: str = Query(None, description="交易类型过滤"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取交易记录"""
    service = BalanceService(db)
    return service.get_records(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        trans_type=type,
    )


@router.get("/users", response_model=BillingUserListResponse)
async def get_users(
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取用户列表（Admin - 用于划拨）"""
    service = BalanceService(db)
    return service.get_users(keyword=keyword, page=page, page_size=page_size)


