"""余额 Service"""
from typing import Optional

from sqlalchemy.orm import Session

from app.repositories.balance_repository import BalanceRepository
from app.repositories.transaction_repository import TransactionRepository
from app.models.transaction import TransactionType
from app.models.user import User, UserRole
from app.schemas.billing import (
    BalanceResponse,
    RechargeResponse,
    TransferResponse,
    ConsumeResponse,
    TransactionListResponse,
    TransactionRecord,
    BillingUserListResponse,
    BillingUserItem,
)
from app.core.exceptions import ValidationError, AuthorizationError, NotFoundError


# 兑换比例（待定，这里暂时设为 1:1）
COIN_EXCHANGE_RATE = 1.0


class BalanceService:
    """余额业务逻辑层"""

    def __init__(self, db: Session):
        self.db = db
        self.balance_repo = BalanceRepository(db)
        self.transaction_repo = TransactionRepository(db)

    def get_balance(self, user_id: int) -> BalanceResponse:
        """获取用户余额"""
        balance = self.balance_repo.get_or_create(user_id)
        return BalanceResponse(balance=float(balance.balance), user_id=user_id)

    def _get_recharge_config(self, config_key: str, default: bool = True) -> bool:
        """获取充值权限配置"""
        from app.repositories.config_repository import ConfigRepository
        config_repo = ConfigRepository(self.db)
        config = config_repo.get_by_group_and_key("system", config_key)
        if config and config.config_value:
            return config.config_value.lower() in ("true", "1", "yes")
        return default

    def recharge(self, user: User, amount: float) -> RechargeResponse:
        """用户充值（模拟）"""
        if amount <= 0:
            raise ValidationError("充值金额必须大于 0")

        # 权限检查：Admin 始终允许，普通用户根据配置决定
        if not user.is_admin():
            if not self._get_recharge_config("allow_user_recharge", True):
                raise AuthorizationError("系统禁止普通用户充值")

        # 获取或创建余额记录
        balance_record = self.balance_repo.get_or_create(user.id)
        balance_before = float(balance_record.balance)

        # 计算代币数量（暂时 1:1）
        coins = amount * COIN_EXCHANGE_RATE
        balance_after = balance_before + coins

        # 更新余额
        balance_record.balance = balance_after
        self.db.flush()

        # 创建交易记录
        transaction = self.transaction_repo.create(
            user_id=user.id,
            trans_type=TransactionType.RECHARGE.value,
            amount=coins,
            balance_before=balance_before,
            balance_after=balance_after,
            description=f"充值 {amount} 元",
        )

        return RechargeResponse(
            balance=balance_after,
            coins=coins,
            transaction_id=transaction.id,
        )

    def transfer(
        self,
        from_user: User,
        target_user_id: int,
        amount: float,
    ) -> TransferResponse:
        """用户划拨"""
        if amount <= 0:
            raise ValidationError("划拨金额必须大于 0")

        if from_user.id == target_user_id:
            raise ValidationError("不能划拨给自己")

        # 检查目标用户是否存在
        from app.repositories.user_repository import UserRepository
        user_repo = UserRepository(self.db)
        target_user = user_repo.get_by_id(target_user_id)
        if not target_user:
            raise NotFoundError("目标用户不存在")

        # 权限检查：只有管理员可以划拨
        if not from_user.is_admin():
            raise AuthorizationError("普通用户无权划拨")

        # 检查余额
        from_balance = self.balance_repo.get_or_create(from_user.id)
        if float(from_balance.balance) < amount:
            raise ValidationError("余额不足")

        # 扣除划出方余额
        balance_before = float(from_balance.balance)
        from_balance.balance = balance_before - amount
        self.db.flush()

        # 增加划入方余额
        to_balance = self.balance_repo.get_or_create(target_user_id)
        to_balance.balance = float(to_balance.balance) + amount
        self.db.flush()

        # 创建划出交易记录
        self.transaction_repo.create(
            user_id=from_user.id,
            trans_type=TransactionType.TRANSFER_OUT.value,
            amount=-amount,
            balance_before=balance_before,
            balance_after=float(from_balance.balance),
            description=f"划拨给 {target_user.username}",
            related_user_id=target_user_id,
        )

        # 创建划入交易记录
        self.transaction_repo.create(
            user_id=target_user_id,
            trans_type=TransactionType.TRANSFER_IN.value,
            amount=amount,
            balance_before=float(to_balance.balance) - amount,
            balance_after=float(to_balance.balance),
            description=f"收到 {from_user.username} 划拨",
            related_user_id=from_user.id,
        )

        return TransferResponse(
            success=True,
            balance=float(from_balance.balance),
            transaction_id=f"txn_transfer_{target_user_id}",
        )

    def consume(
        self,
        user_id: int,
        amount: float,
        description: str,
        feature: str,
    ) -> ConsumeResponse:
        """消费扣费"""
        if amount <= 0:
            raise ValidationError("消费金额必须大于 0")

        # 使用 FOR UPDATE 获取余额记录并加行级锁，防止并发扣款
        balance_record = self.balance_repo.get_for_update(user_id)
        if float(balance_record.balance) < amount:
            raise ValidationError("余额不足")

        # 扣除余额（此时其他事务无法获取同一行锁）
        balance_before = float(balance_record.balance)
        balance_record.balance = balance_before - amount
        self.db.flush()

        # 创建消费记录
        transaction = self.transaction_repo.create(
            user_id=user_id,
            trans_type=TransactionType.CONSUME.value,
            amount=-amount,
            balance_before=balance_before,
            balance_after=float(balance_record.balance),
            description=f"{description} ({feature})",
        )

        return ConsumeResponse(
            success=True,
            balance=float(balance_record.balance),
            transaction_id=transaction.id,
        )

    def get_records(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        trans_type: str = None,
    ) -> TransactionListResponse:
        """获取交易记录"""
        skip = (page - 1) * page_size
        transactions = self.transaction_repo.get_by_user(
            user_id, skip=skip, limit=page_size, trans_type=trans_type
        )
        total = self.transaction_repo.count_by_user(user_id, trans_type)

        records = []
        for txn in transactions:
            # 生成简化 description，不暴露用户关联信息
            if txn.type == TransactionType.TRANSFER_IN.value:
                desc = f"划拨收入 +{abs(float(txn.amount))}"
            elif txn.type == TransactionType.TRANSFER_OUT.value:
                desc = f"划拨支出 -{abs(float(txn.amount))}"
            elif txn.type == TransactionType.RECHARGE.value:
                desc = f"充值 +{abs(float(txn.amount))}"
            else:
                desc = txn.description  # consume 等保持原样
            records.append(TransactionRecord(
                id=txn.id,
                type=txn.type,
                amount=float(txn.amount),
                balance_after=float(txn.balance_after),
                description=desc,
                created_at=txn.created_at,
            ))

        return TransactionListResponse(
            records=records,
            total=total,
            page=page,
            page_size=page_size,
        )

    def get_users(
        self,
        keyword: str = None,
        page: int = 1,
        page_size: int = 20,
    ) -> BillingUserListResponse:
        """获取用户列表（Admin用）"""
        from app.repositories.user_repository import UserRepository
        user_repo = UserRepository(self.db)
        skip = (page - 1) * page_size
        users = user_repo.list(skip=skip, limit=page_size, keyword=keyword)
        total = user_repo.count(keyword=keyword)

        # 批量查询所有用户的余额，避免 N+1 查询
        user_ids = [u.id for u in users]
        balances_map = self.balance_repo.get_by_user_ids(user_ids)

        user_items = []
        for user in users:
            balance = balances_map.get(user.id)
            user_items.append(BillingUserItem(
                id=user.id,
                username=user.username,
                role=user.role,
                balance=float(balance.balance) if balance else 0.0,
            ))

        return BillingUserListResponse(
            users=user_items,
            total=total,
            page=page,
            page_size=page_size,
        )

