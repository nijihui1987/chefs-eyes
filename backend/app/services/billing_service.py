"""账单 Service"""
from sqlalchemy.orm import Session

from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import (
    BillingListResponse,
    BillingStatsResponse,
    BillingResponse,
    MonthlyAmount,
)


class BillingService:
    """账单业务逻辑层"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = BillingRepository(db)

    def get_bills(self, user_id: int, page: int = 1, page_size: int = 20) -> BillingListResponse:
        """获取用户的账单列表"""
        skip = (page - 1) * page_size
        bills = self.repo.get_by_user(user_id, skip=skip, limit=page_size)
        total = self.repo.count_by_user(user_id)

        return BillingListResponse(
            bills=[BillingResponse.model_validate(b) for b in bills],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get_stats(self, user_id: int) -> BillingStatsResponse:
        """获取用户的账单统计"""
        total_amount = self.repo.get_total_amount_by_user(user_id)
        task_count = self.repo.count_tasks_by_user(user_id)
        monthly_amount_raw = self.repo.get_monthly_amount_by_user(user_id)

        monthly_amount = [MonthlyAmount(**item) for item in monthly_amount_raw]

        return BillingStatsResponse(
            total_amount=total_amount,
            task_count=task_count,
            monthly_amount=monthly_amount,
        )

    def create_bill(
        self,
        user_id: int,
        bill_type: str,
        description: str,
        amount: float
    ) -> BillingResponse:
        """创建账单（供其他服务调用）"""
        bill = self.repo.create(
            user_id=user_id,
            bill_type=bill_type,
            description=description,
            amount=amount,
        )
        return BillingResponse.model_validate(bill)