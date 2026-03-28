"""操作日志 API"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.models.operation_log import OperationLog
from app.schemas.operation_log import (
    OperationLogCreate,
    OperationLogItem,
    OperationLogListResponse,
)


router = APIRouter(prefix="/system/operation-logs", tags=["操作日志"])


@router.get("", response_model=OperationLogListResponse)
async def get_operation_logs(
    user_id: Optional[int] = Query(None, description="用户ID过滤"),
    action_type: Optional[str] = Query(None, description="操作类型过滤"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取操作日志列表（Admin）"""
    query = db.query(OperationLog)

    # 过滤条件
    if user_id is not None:
        query = query.filter(OperationLog.user_id == user_id)
    if action_type is not None:
        query = query.filter(OperationLog.action == action_type)
    if start_date is not None:
        query = query.filter(OperationLog.created_at >= start_date)
    if end_date is not None:
        query = query.filter(OperationLog.created_at <= end_date)

    # 总数
    total = query.count()

    # 分页
    logs = (
        query
        .order_by(desc(OperationLog.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return OperationLogListResponse(
        logs=[OperationLogItem.model_validate(log) for log in logs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=OperationLogItem)
async def create_operation_log(
    data: OperationLogCreate,
    db: Session = Depends(get_db),
):
    """创建操作日志（供其他服务调用）"""
    log = OperationLog(
        user_id=data.user_id,
        action=data.action,
        target=data.target,
        description=data.description,
        created_at=datetime.utcnow(),
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return OperationLogItem.model_validate(log)