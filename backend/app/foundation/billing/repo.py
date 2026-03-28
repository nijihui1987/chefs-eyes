"""账单 Repository"""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import UserBalance, Transaction, TransactionType


class BillingRepository:
    """账单数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_balance(self, user_id: int) -> Optional[UserBalance]:
        """获取用户余额"""
        result = self.db.execute(
            select(UserBalance).where(UserBalance.user_id == user_id)
        )
        return result.scalar_one_or_none()

    def get_or_create_balance(self, user_id: int) -> UserBalance:
        """获取或创建用户余额记录"""
        balance = self.get_balance(user_id)
        if not balance:
            balance = UserBalance(user_id=user_id, balance=Decimal("0.00"))
            self.db.add(balance)
            self.db.flush()
            self.db.refresh(balance)
        return balance

    def get_balance_for_update(self, user_id: int) -> UserBalance:
        """获取用户余额记录并加行级锁（用于防止并发扣款）"""
        result = self.db.execute(
            select(UserBalance)
            .where(UserBalance.user_id == user_id)
            .with_for_update()
        )
        balance = result.scalar_one_or_none()
        if not balance:
            # 如果不存在，先创建（不加锁），因为新记录不存在并发问题
            balance = self.get_or_create_balance(user_id)
        return balance

    def update_balance(self, user_id: int, new_balance: Decimal) -> UserBalance:
        """更新用户余额"""
        balance = self.get_or_create_balance(user_id)
        balance.balance = new_balance
        self.db.flush()
        self.db.refresh(balance)
        return balance

    def create_transaction(
        self,
        user_id: int,
        trans_type: str,
        amount: Decimal,
        balance_before: Decimal,
        balance_after: Decimal,
        description: Optional[str] = None,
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
            created_at=datetime.now(),
        )
        self.db.add(transaction)
        self.db.flush()
        self.db.refresh(transaction)
        return transaction

    def get_transaction_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """根据ID获取交易记录"""
        result = self.db.execute(
            select(Transaction).where(Transaction.id == transaction_id)
        )
        return result.scalar_one_or_none()

    def get_transactions(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        trans_type: Optional[str] = None,
    ) -> List[Transaction]:
        """获取用户的交易记录列表"""
        query = select(Transaction).where(Transaction.user_id == user_id)
        if trans_type:
            query = query.where(Transaction.type == trans_type)
        query = query.order_by(Transaction.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        result = self.db.execute(query)
        return list(result.scalars().all())

    def count_transactions(self, user_id: int, trans_type: Optional[str] = None) -> int:
        """统计用户的交易记录数量"""
        query = select(func.count(Transaction.id)).where(Transaction.user_id == user_id)
        if trans_type:
            query = query.where(Transaction.type == trans_type)
        result = self.db.execute(query)
        return result.scalar_one()

    def get_all_balances(self) -> List[UserBalance]:
        """获取所有用户余额列表"""
        result = self.db.execute(select(UserBalance).order_by(UserBalance.user_id))
        return list(result.scalars().all())

    def count_all_balances(self) -> int:
        """统计所有用户余额记录数量"""
        result = self.db.execute(select(func.count(UserBalance.id)))
        return result.scalar_one()

    def deduct_balance(
        self,
        user_id: int,
        amount: Decimal,
        description: str,
    ) -> bool:
        """扣减余额（带并发保护）

        Args:
            user_id: 用户ID
            amount: 扣减金额
            description: 消费描述

        Returns:
            bool: 扣减是否成功（余额不足时返回False）
        """
        # 使用 FOR UPDATE 获取余额记录并加行级锁，防止并发扣款
        balance = self.get_balance_for_update(user_id)

        if balance.balance < amount:
            return False

        balance_before = balance.balance
        balance.balance = balance_before - amount
        self.db.flush()

        # 创建消费交易记录
        self.create_transaction(
            user_id=user_id,
            trans_type=TransactionType.CONSUME.value,
            amount=-amount,
            balance_before=balance_before,
            balance_after=balance.balance,
            description=description,
        )

        return True

    def add_balance(
        self,
        user_id: int,
        amount: Decimal,
        trans_type: str,
        description: str,
    ) -> Transaction:
        """增加余额

        Args:
            user_id: 用户ID
            amount: 增加金额
            trans_type: 交易类型（recharge/refund）
            description: 描述

        Returns:
            Transaction: 创建的交易记录
        """
        balance = self.get_or_create_balance(user_id)
        balance_before = balance.balance
        balance.balance = balance_before + amount
        self.db.flush()

        return self.create_transaction(
            user_id=user_id,
            trans_type=trans_type,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance.balance,
            description=description,
        )
