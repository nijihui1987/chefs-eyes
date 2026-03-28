"""账单 Service"""
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from app.models import TransactionType
from app.foundation.billing.repo import BillingRepository
from app.foundation.billing.schema import (
    BalanceResponse,
    RechargeResponse,
    ConsumeResponse,
    RefundResponse,
    TransactionListResponse,
    TransactionResponse,
    UserBalanceListResponse,
    UserBalanceItem,
    BalanceAdjustRequest,
    BalanceAdjustResponse,
)
from app.core.exceptions import ValidationError


class InsufficientBalanceError(ValidationError):
    """余额不足异常"""

    def __init__(self, detail: str = "余额不足"):
        super().__init__(detail=detail)


class BillingService:
    """账单业务逻辑层"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = BillingRepository(db)

    def get_balance(self, user_id: int) -> Decimal:
        """获取用户余额

        Args:
            user_id: 用户ID

        Returns:
            Decimal: 用户余额
        """
        balance = self.repo.get_or_create_balance(user_id)
        return balance.balance

    def get_balance_response(self, user_id: int) -> BalanceResponse:
        """获取用户余额响应

        Args:
            user_id: 用户ID

        Returns:
            BalanceResponse: 余额响应
        """
        balance = self.repo.get_or_create_balance(user_id)
        return BalanceResponse(balance=balance.balance, user_id=user_id)

    def recharge(self, user_id: int, amount: Decimal) -> RechargeResponse:
        """用户充值

        Args:
            user_id: 用户ID
            amount: 充值金额（金币）

        Returns:
            RechargeResponse: 充值响应

        Raises:
            ValidationError: 充值金额必须大于0
        """
        if amount <= 0:
            raise ValidationError("充值金额必须大于 0")

        transaction = self.repo.add_balance(
            user_id=user_id,
            amount=amount,
            trans_type=TransactionType.RECHARGE.value,
            description=f"充值 {amount} 金币",
        )

        return RechargeResponse(
            transaction_id=transaction.id,
            balance=transaction.balance_after,
            amount=amount,
        )

    def consume(
        self,
        user_id: int,
        amount: Decimal,
        task_id: str,
        description: str,
    ) -> ConsumeResponse:
        """消费扣费

        余额不足时会抛出异常。

        Args:
            user_id: 用户ID
            amount: 消费金额（金币）
            task_id: 关联任务ID
            description: 消费描述

        Returns:
            ConsumeResponse: 消费响应

        Raises:
            InsufficientBalanceError: 余额不足
            ValidationError: 消费金额必须大于0
        """
        if amount <= 0:
            raise ValidationError("消费金额必须大于 0")

        success = self.repo.deduct_balance(
            user_id=user_id,
            amount=amount,
            description=description,
        )

        if not success:
            raise InsufficientBalanceError(f"余额不足，当前余额为 {self.get_balance(user_id)} 金币")

        # 获取最新的余额
        balance = self.repo.get_balance(user_id)
        # 获取刚创建的交易记录
        transactions = self.repo.get_transactions(user_id, page=1, page_size=1)
        transaction = transactions[0] if transactions else None

        return ConsumeResponse(
            transaction_id=transaction.id if transaction else "",
            balance=balance.balance if balance else Decimal("0.00"),
            success=True,
        )

    def refund(
        self,
        user_id: int,
        task_id: str,
        amount: Decimal,
        reason: str,
    ) -> RefundResponse:
        """退款

        Args:
            user_id: 用户ID
            task_id: 关联任务ID
            amount: 退款金额（金币）
            reason: 退款原因

        Returns:
            RefundResponse: 退款响应

        Raises:
            ValidationError: 退款金额必须大于0
        """
        if amount <= 0:
            raise ValidationError("退款金额必须大于 0")

        transaction = self.repo.add_balance(
            user_id=user_id,
            amount=amount,
            trans_type=TransactionType.REFUND.value,
            description=f"退款: {reason}",
        )

        return RefundResponse(
            transaction_id=transaction.id,
            balance=transaction.balance_after,
            success=True,
        )

    def get_transaction_history(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        trans_type: Optional[str] = None,
    ) -> TransactionListResponse:
        """获取交易记录

        Args:
            user_id: 用户ID
            page: 页码（从1开始）
            page_size: 每页数量
            trans_type: 交易类型过滤（可选）

        Returns:
            TransactionListResponse: 分页的交易记录
        """
        transactions = self.repo.get_transactions(
            user_id=user_id,
            page=page,
            page_size=page_size,
            trans_type=trans_type,
        )
        total = self.repo.count_transactions(user_id, trans_type)

        records = [
            TransactionResponse(
                id=t.id,
                user_id=t.user_id,
                type=t.type,
                amount=t.amount,
                balance_before=t.balance_before,
                balance_after=t.balance_after,
                description=t.description,
                task_id=t.task_id,
                created_at=t.created_at,
            )
            for t in transactions
        ]

        return TransactionListResponse(
            records=records,
            total=total,
            page=page,
            page_size=page_size,
        )

    def get_balance_by_user_id(self, user_id: int) -> BalanceResponse:
        """获取用户余额（兼容性别名）

        Args:
            user_id: 用户ID

        Returns:
            BalanceResponse: 余额响应
        """
        return self.get_balance_response(user_id)

    def get_all_balances(self) -> UserBalanceListResponse:
        """获取所有用户余额列表（管理员用）

        Returns:
            UserBalanceListResponse: 所有用户余额列表
        """
        balances = self.repo.get_all_balances()
        total = self.repo.count_all_balances()

        records = [
            UserBalanceItem(
                user_id=b.user_id,
                balance=b.balance,
                created_at=b.created_at,
            )
            for b in balances
        ]

        return UserBalanceListResponse(records=records, total=total)

    def adjust_balance(
        self,
        user_id: int,
        amount: Decimal,
        reason: str,
    ) -> BalanceAdjustResponse:
        """调整用户余额（管理员操作）

        Args:
            user_id: 用户ID
            amount: 调整金额（正数为增加，负数为减少）
            reason: 调整原因

        Returns:
            BalanceAdjustResponse: 调整结果

        Raises:
            ValidationError: 调整金额为0或余额不足
        """
        if amount == 0:
            raise ValidationError("调整金额不能为 0")

        # 检查余额是否足够（仅在减少时检查）
        if amount < 0:
            current_balance = self.get_balance(user_id)
            if current_balance < abs(amount):
                raise ValidationError(f"余额不足，当前余额为 {current_balance} 金币")

        # 执行调整
        transaction = self.repo.add_balance(
            user_id=user_id,
            amount=amount,
            trans_type=TransactionType.ADMIN_ADJUST.value,
            description=f"管理员调整: {reason}",
        )

        return BalanceAdjustResponse(
            success=True,
            new_balance=transaction.balance_after,
            transaction_id=transaction.id,
        )
