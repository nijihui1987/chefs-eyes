"""账单 Repository"""
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.billing import Billing, BillType


class BillingRepository:
    """账单数据访问层"""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: int,
        bill_type: str,
        description: str,
        amount: float
    ) -> Billing:
        """创建账单"""
        billing = Billing(
            user_id=user_id,
            type=bill_type,
            description=description,
            amount=amount,
        )
        self.db.add(billing)
        self.db.flush()
        self.db.refresh(billing)
        return billing

    def get_by_user(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> list[Billing]:
        """获取用户的账单列表"""
        result = self.db.execute(
            select(Billing)
            .where(Billing.user_id == user_id)
            .order_by(Billing.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    def count_by_user(self, user_id: int) -> int:
        """统计用户的账单数量"""
        result = self.db.execute(
            select(func.count(Billing.id)).where(Billing.user_id == user_id)
        )
        return result.scalar_one()

    def get_total_amount_by_user(self, user_id: int) -> float:
        """获取用户总消费金额"""
        result = self.db.execute(
            select(func.coalesce(func.sum(Billing.amount), 0))
            .where(Billing.user_id == user_id)
        )
        return float(result.scalar_one())

    def count_tasks_by_user(self, user_id: int) -> int:
        """统计用户的任务账单数量"""
        result = self.db.execute(
            select(func.count(Billing.id))
            .where(Billing.user_id == user_id, Billing.type == BillType.TASK.value)
        )
        return result.scalar_one()

    def get_monthly_amount_by_user(self, user_id: int) -> list[dict]:
        """获取用户月度账单统计"""
        # 使用 strftime 提取年月
        from sqlalchemy import func as sql_func

        result = self.db.execute(
            select(
                sql_func.date_format(Billing.created_at, '%Y-%m').label('month'),
                sql_func.sum(Billing.amount).label('amount')
            )
            .where(Billing.user_id == user_id)
            .group_by(sql_func.date_format(Billing.created_at, '%Y-%m'))
            .order_by(sql_func.date_format(Billing.created_at, '%Y-%m').desc())
            .limit(12)
        )
        return [{"month": row.month, "amount": float(row.amount)} for row in result.all()]