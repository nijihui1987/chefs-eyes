"""账单数据模型"""
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Text, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class BillType(str, Enum):
    """账单类型枚举"""
    TASK = "task"                    # 任务消费
    SUBSCRIPTION = "subscription"    # 订阅费用
    TOPUP = "topup"                 # 充值


class Billing(Base):
    """账单表"""

    __tablename__ = "billing"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(String(20), nullable=False, default=BillType.TASK.value)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0.00)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    def __repr__(self):
        return f"<Billing {self.id}>"