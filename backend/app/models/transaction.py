"""交易记录模型"""
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TransactionType(str, Enum):
    """交易类型枚举"""
    RECHARGE = "recharge"           # 充值
    TRANSFER_IN = "transfer_in"     # 划拨收入
    TRANSFER_OUT = "transfer_out"   # 划拨支出
    CONSUME = "consume"             # 消费
    ADMIN_ADJUST = "admin_adjust"  # 管理员调整


class Transaction(Base):
    """交易记录表"""

    __tablename__ = "transactions"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    balance_before: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    balance_after: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    related_user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def __repr__(self):
        return f"<Transaction {self.id}: {self.type} {self.amount}>"
