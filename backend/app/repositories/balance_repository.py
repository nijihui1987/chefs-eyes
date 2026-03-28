"""用户余额 Repository"""
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_balance import UserBalance


class BalanceRepository:
    """用户余额数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_user_id(self, user_id: int) -> Optional[UserBalance]:
        """根据用户ID获取余额"""
        result = self.db.execute(
            select(UserBalance).where(UserBalance.user_id == user_id)
        )
        return result.scalar_one_or_none()

    def create(self, user_id: int, initial_balance: float = 0.00) -> UserBalance:
        """创建用户余额记录"""
        balance = UserBalance(user_id=user_id, balance=initial_balance)
        self.db.add(balance)
        self.db.flush()
        self.db.refresh(balance)
        return balance

    def update_balance(self, user_id: int, new_balance: float) -> UserBalance:
        """更新用户余额"""
        balance = self.get_by_user_id(user_id)
        if not balance:
            balance = self.create(user_id, new_balance)
        else:
            balance.balance = new_balance
            self.db.flush()
            self.db.refresh(balance)
        return balance

    def get_or_create(self, user_id: int) -> UserBalance:
        """获取或创建用户余额记录"""
        balance = self.get_by_user_id(user_id)
        if not balance:
            balance = self.create(user_id, 0.00)
        return balance

    def get_for_update(self, user_id: int) -> UserBalance:
        """获取用户余额记录并加行级锁（用于防止并发扣款）"""
        result = self.db.execute(
            select(UserBalance)
            .where(UserBalance.user_id == user_id)
            .with_for_update()
        )
        balance = result.scalar_one_or_none()
        if not balance:
            # 如果不存在，先创建（不加锁），因为新记录不存在并发问题
            balance = self.create(user_id, 0.00)
        return balance

    def get_by_user_ids(self, user_ids: list[int]) -> dict[int, UserBalance]:
        """批量获取用户余额记录（用于避免 N+1 查询）"""
        if not user_ids:
            return {}
        result = self.db.execute(
            select(UserBalance).where(UserBalance.user_id.in_(user_ids))
        )
        balances = result.scalars().all()
        return {b.user_id: b for b in balances}
