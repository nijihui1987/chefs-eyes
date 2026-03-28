"""任务 API"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.foundation.task.schema import (
    TaskCreate,
    TaskResponse,
    TaskListResponse,
    TaskConfirmRequest,
    TaskAdvanceRequest,
    TaskCompleteRequest,
    TaskFailRequest,
)
from app.foundation.task.service import TaskService

router = APIRouter(prefix="/tasks", tags=["任务"])


@router.post("", response_model=TaskResponse)
async def create_task(
    request: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建任务"""
    service = TaskService(db)
    return service.create_task(
        user_id=current_user.id,
        plugin_id=request.plugin_id,
        initial_data=request.initial_data,
    )


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="按状态过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取任务列表（分页）"""
    service = TaskService(db)
    return service.get_user_tasks(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        status=status,
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取任务详情"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权访问此任务")

    return task


@router.delete("/{task_id}")
async def cancel_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """取消任务"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权操作此任务")

    return service.cancel_task(task_id)


@router.post("/{task_id}/advance", response_model=TaskResponse)
async def advance_task_step(
    task_id: str,
    request: TaskAdvanceRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """推进任务步骤"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权操作此任务")

    return service.advance_step(task_id, request.next_step, request.step_data)


@router.post("/{task_id}/confirm", response_model=TaskResponse)
async def confirm_task_step(
    task_id: str,
    request: TaskConfirmRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """确认任务步骤（用户选择数据后继续执行）"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权操作此任务")

    return service.confirm_step(task_id, request.selected_data)


@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: str,
    request: TaskCompleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """完成任务"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权操作此任务")

    return service.complete_task(task_id, request.result)


@router.post("/{task_id}/fail", response_model=TaskResponse)
async def fail_task(
    task_id: str,
    request: TaskFailRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """标记任务失败"""
    service = TaskService(db)
    task = service.get_task(task_id)

    # 检查任务所属用户
    if task.user_id != current_user.id and not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("无权操作此任务")

    return service.fail_task(task_id, request.error)


@router.delete("/{task_id}/delete")
async def delete_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除任务（仅管理员）"""
    if not current_user.is_admin():
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("需要管理员权限")

    service = TaskService(db)
    service.delete_task(task_id)
    return {"message": "任务已删除"}