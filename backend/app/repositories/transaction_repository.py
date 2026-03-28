"""交易记录 Repository"""
import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Tuple

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction, TransactionType


class TransactionRepository:
    """交易记录数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: int,
        trans_type: str,
        amount: float,
        balance_before: float,
        balance_after: float,
        description: str = None,
        related_user_id: int = None,
    ) -> Transaction:
        """创建交易记录"""
        transaction = Transaction(
            id=f"txn_{uuid.uuid4().hex[:16]}",
            user_id=user_id,
            type=trans_type,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            description=description,
            related_user_id=related_user_id,
            created_at=datetime.now(),
        )
        self.db.add(transaction)
        self.db.flush()
        self.db.refresh(transaction)
        return transaction

    def get_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """根据ID获取交易记录"""
        result = self.db.execute(
            select(Transaction).where(Transaction.id == transaction_id)
        )
        return result.scalar_one_or_none()

    def get_by_user(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        trans_type: str = None,
    ) -> List[Transaction]:
        """获取用户的交易记录列表"""
        query = select(Transaction).where(Transaction.user_id == user_id)
        if trans_type:
            query = query.where(Transaction.type == trans_type)
        query = query.order_by(Transaction.created_at.desc()).offset(skip).limit(limit)
        result = self.db.execute(query)
        return list(result.scalars().all())

    def count_by_user(self, user_id: int, trans_type: str = None) -> int:
        """统计用户的交易记录数量"""
        query = select(func.count(Transaction.id)).where(Transaction.user_id == user_id)
        if trans_type:
            query = query.where(Transaction.type == trans_type)
        result = self.db.execute(query)
        return result.scalar_one()

    def get_related_user_name(self, user_id: int) -> Optional[str]:
        """获取关联用户名"""
        from app.models.user import User
        result = self.db.execute(select(User.username).where(User.id == user_id))
        return result.scalar_one_or_none()

    def get_consumption_7d(self, user_id: int) -> float:
        """获取用户近7天积分消耗总额"""
        seven_days_ago = datetime.now() - timedelta(days=7)
        query = select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.CONSUME.value,
            Transaction.created_at >= seven_days_ago,
        )
        result = self.db.execute(query)
        value = result.scalar_one_or_none()
        return abs(float(value)) if value else 0.0

    def get_total_recharge(self, user_id: int) -> float:
        """获取用户累计充值金额（人民币，不是积分）"""
        # 充值金额是正数，记录的是代币数量
        # 根据 coin_exchange_rate 换算，假设是 1:1 的比例
        query = select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.RECHARGE.value,
        )
        result = self.db.execute(query)
        value = result.scalar_one_or_none()
        # 充值金额存在 amount 中，需要根据 COIN_EXCHANGE_RATE 换算回人民币
        # 暂时按 1:1 处理，即 amount 就是人民币金额
        return abs(float(value)) if value else 0.0
