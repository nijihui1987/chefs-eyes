"""大师成相 API 路由"""
import logging
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from pydantic import BaseModel
from starlette.responses import JSONResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.core.exceptions import NotFoundError, ValidationError
from app.models.user import User
from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.models.transaction import Transaction, TransactionType

logger = logging.getLogger(__name__)
from app.schemas.masterpiece import (
    MasterpieceTaskCreate,
    MasterpieceTaskUpdate,
    MasterpieceTaskSelect,
    MasterpieceTaskResponse,
    MasterpieceTaskListResponse,
    MasterpieceTaskCreateResponse,
    MasterpieceSelectResponse,
    BackgroundMatchRequest,
    BackgroundMatchResponse,
    MessageResponse,
    DishRecognizeRequest,
    DishRecognizeResponse,
    MasterpieceConfigResponse,
    MasterpieceConfigUpdate,
    MasterpieceConsumeRequest,
    MasterpieceConsumeResponse,
    TaskGenerateRequest,
    TaskGenerateResponse,
    BackgroundImageListResponse,
    BackgroundImageUploadResponse,
    BackgroundImageItem,
    ConfirmStepRequest,
    ConfirmStepResponse,
    AuditTaskRequest,
    AuditTaskResponse,
    PendingAuditTaskResponse,
)
from app.services.masterpiece_service import MasterpieceService
from app.services.rate_limiter_service import rate_limiter


router = APIRouter(prefix="/masterpiece", tags=["大师成相"])


# ---------- 速率限制状态 ----------

class RateLimitStatusResponse(BaseModel):
    """速率限制状态响应"""
    is_blocked: bool = False
    remaining_seconds: int = 0
    window_seconds: int = 300
    max_attempts: int = 3
    block_seconds: int = 900


class DashboardStatsResponse(BaseModel):
    """仪表盘统计响应"""
    total_users: int = 0
    total_tasks: int = 0
    completed_tasks: int = 0
    total_consumption: float = 0.0
    today_recharge: float = 0.0
    today_consume: float = 0.0


@router.get("/rate_limit_status", response_model=RateLimitStatusResponse)
async def get_rate_limit_status(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取当前用户的速率限制状态（公开）"""
    from app.services.rate_limiter_service import rate_limiter

    is_blocked, remaining = rate_limiter.is_blocked(_.id, db)
    config = rate_limiter._get_config(db)

    return RateLimitStatusResponse(
        is_blocked=is_blocked,
        remaining_seconds=remaining,
        window_seconds=config.window_seconds,
        max_attempts=config.max_attempts,
        block_seconds=config.block_seconds,
    )


@router.get(
    "/stats",
    response_model=DashboardStatsResponse,
    summary="获取仪表盘统计",
    description="获取仪表盘统计数据（Admin）",
)
async def get_stats(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    获取仪表盘统计数据

    - **total_users**: 用户总数
    - **total_tasks**: 任务总数
    - **completed_tasks**: 已完成任务数
    - **total_consumption**: 历史总消费
    - **today_recharge**: 今日充值
    - **today_consume**: 今日消费
    """
    today = date.today()

    # 用户总数
    total_users = db.query(func.count(User.id)).scalar() or 0

    # 任务总数
    total_tasks = db.query(func.count(SmartSliceTask.id)).scalar() or 0

    # 已完成任务数
    completed_tasks = db.query(
        func.count(SmartSliceTask.id)
    ).filter(
        SmartSliceTask.status == SmartSliceTaskStatus.DONE.value
    ).scalar() or 0

    # 历史总消费
    total_consumption = db.query(
        func.sum(Transaction.amount)
    ).filter(
        Transaction.type == TransactionType.CONSUME.value
    ).scalar() or 0.0

    # 今日充值
    today_recharge = db.query(
        func.sum(Transaction.amount)
    ).filter(
        Transaction.type == TransactionType.RECHARGE.value,
        func.date(Transaction.created_at) == today
    ).scalar() or 0.0

    # 今日消费
    today_consume = db.query(
        func.sum(Transaction.amount)
    ).filter(
        Transaction.type == TransactionType.CONSUME.value,
        func.date(Transaction.created_at) == today
    ).scalar() or 0.0

    return DashboardStatsResponse(
        total_users=total_users,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        total_consumption=float(total_consumption),
        today_recharge=float(today_recharge),
        today_consume=float(today_consume),
    )


def task_to_response(task) -> MasterpieceTaskResponse:
    """将任务模型转换为响应模型"""
    from app.schemas.masterpiece import GenerationImageItem, GenerationProgress

    # 从 recognized_data 中提取背景图
    recognized_data = task.get_recognized_data()
    backgrounds = []
    if recognized_data and "background_urls" in recognized_data:
        urls = recognized_data["background_urls"]
        scores = recognized_data.get("background_scores", [])
        for i, url in enumerate(urls):
            backgrounds.append({
                "url": url,
                "score": scores[i] if i < len(scores) else 0.0
            })

    # 获取生成进度
    generation_progress = task.get_generation_progress()
    progress_obj = None
    if generation_progress and generation_progress.get("total", 0) > 0:
        progress_obj = GenerationProgress(
            current=generation_progress.get("current", 0),
            total=generation_progress.get("total", 0),
            message=generation_progress.get("message", "")
        )

    # 获取生成图片详细状态
    generated_images_detail = task.get_generated_images_detail()
    detail_list = [
        GenerationImageItem(
            index=img.get("index", i),
            url=img.get("url"),
            status=img.get("status", "pending"),
            error=img.get("error")
        )
        for i, img in enumerate(generated_images_detail)
    ]

    return MasterpieceTaskResponse(
        id=task.id,
        image_url=task.image_url,
        dish_name=task.dish_name,
        status=task.status,
        recognized_items=task.get_recognized_items(),
        generated_images=task.get_generated_images(),
        generated_images_detail=detail_list,
        selected_images=task.get_selected_images(),
        hd_images=task.get_hd_images(),
        backgrounds=backgrounds,
        error_message=task.error_message,
        created_at=task.created_at,
        completed_at=task.completed_at,
        generation_progress=progress_obj,
        success_count=task.get_success_count(),
        failed_count=task.get_failed_count(),
    )


@router.post(
    "/tasks",
    response_model=MasterpieceTaskCreateResponse,
    summary="创建任务",
    description="创建大师成相任务（自动完成向量检索）",
)
async def create_task(
    request: MasterpieceTaskCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    创建大师成相任务

    - **image_url**: 原始菜品图片 URL
    - **dish_name**: 菜名
    - **recognized_items**: 已识别出的食材列表（可选）

    创建任务时会自动：
    1. 执行向量检索获取背景图
    2. 将背景图 URL 保存到任务中
    3. 返回背景图列表供用户选择
    """
    try:
        service = MasterpieceService(db)
        task, backgrounds = await service.create_task(user.id, request)
        return MasterpieceTaskCreateResponse(
            task_id=task.id,
            status=task.status,
            created_at=task.created_at,
            backgrounds=backgrounds,
        )
    except Exception as e:
        logger.error(f"创建任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建任务失败，请稍后重试",
        )


@router.get(
    "/tasks",
    response_model=MasterpieceTaskListResponse,
    summary="获取任务列表",
    description="获取当前用户的任务列表",
)
async def get_tasks(
    task_status: str | None = Query(None, description="状态过滤"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取任务列表

    - **task_status**: 状态过滤（可选）
    - **page**: 页码
    - **page_size**: 每页数量
    """
    try:
        service = MasterpieceService(db)
        tasks, total = await service.get_tasks(
            user_id=user.id,
            status=task_status,
            page=page,
            page_size=page_size,
        )
        return MasterpieceTaskListResponse(
            tasks=[task_to_response(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
        )
    except Exception as e:
        logger.error(f"获取任务列表失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取任务列表失败，请稍后重试",
        )


@router.get(
    "/tasks/{task_id}",
    response_model=MasterpieceTaskResponse,
    summary="获取任务详情",
    description="获取指定任务的详细信息",
)
async def get_task(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取任务详情

    - **task_id**: 任务 ID
    """
    try:
        service = MasterpieceService(db)
        task = await service.get_task_for_polling(task_id)
        return task_to_response(task)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"获取任务详情失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取任务详情失败，请稍后重试",
        )


@router.put(
    "/tasks/{task_id}",
    response_model=MasterpieceTaskCreateResponse,
    summary="更新任务信息",
    description="更新任务信息并重新执行向量检索（用户修改识别结果后提交）",
)
async def update_task(
    task_id: str,
    request: MasterpieceTaskUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    更新任务信息

    - **task_id**: 任务 ID
    - **dish_name**: 菜名
    - **recognized_items**: 已识别出的食材列表

    更新后自动执行向量检索，返回新的背景图列表
    """
    try:
        service = MasterpieceService(db)
        task, backgrounds = await service.update_task(task_id, user.id, request)
        return MasterpieceTaskCreateResponse(
            task_id=task.id,
            status=task.status,
            created_at=task.created_at,
            backgrounds=backgrounds,
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"更新任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新任务失败，请稍后重试",
        )


@router.post(
    "/tasks/{task_id}/select",
    response_model=MasterpieceSelectResponse,
    summary="提交图片选择",
    description="用户选择生成的图片用于高清处理",
)
async def select_images(
    task_id: str,
    request: MasterpieceTaskSelect,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    提交图片选择

    - **task_id**: 任务 ID
    - **selected_indices**: 选择的图片索引列表
    """
    try:
        service = MasterpieceService(db)
        task = await service.select_images(task_id, user.id, request)
        return MasterpieceSelectResponse(
            task_id=task.id,
            status=task.status,
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"提交选择失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="提交选择失败，请稍后重试",
        )


@router.delete(
    "/tasks/{task_id}",
    response_model=MessageResponse,
    summary="取消任务",
    description="取消指定的任务",
)
async def cancel_task(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    取消任务

    - **task_id**: 任务 ID
    """
    try:
        service = MasterpieceService(db)
        await service.cancel_task(task_id, user.id)
        return MessageResponse(message="任务已取消")
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"取消任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="取消任务失败，请稍后重试",
        )


@router.post(
    "/tasks/{task_id}/restore",
    response_model=MessageResponse,
    summary="恢复任务",
    description="恢复已删除的任务（Admin）",
)
async def restore_task(
    task_id: str,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """恢复已删除的任务（Admin）"""
    try:
        service = MasterpieceService(db)
        await service.restore_task(task_id)
        return MessageResponse(message="任务已恢复")
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"恢复任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="恢复任务失败，请稍后重试",
        )


@router.post(
    "/match",
    response_model=BackgroundMatchResponse,
    summary="背景图匹配",
    description="根据菜名和食材搜索匹配的背景图",
)
async def match_background(
    request: BackgroundMatchRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    背景图匹配

    - **dish_name**: 菜名
    - **recognized_items**: 识别出的食材列表
    - **limit**: 返回数量（默认3）
    """
    try:
        service = MasterpieceService(db)
        return await service.match_background(request)
    except Exception as e:
        logger.error(f"背景图匹配失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="背景图匹配失败，请稍后重试",
        )


# ============== 菜品识别 ==============

@router.post(
    "/recognize",
    summary="菜品识别",
    description="上传图片，获取菜品识别结果（第一步）",
)
async def recognize_dish(
    request: DishRecognizeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    菜品识别

    - **image_url**: 菜品图片 URL

    返回结构化 JSON：dish_name, business_type, cuisine_type, main_ingredients, cooking_method, description, photo_tips, search_text

    防恶意机制：5分钟内3次错误后停用15分钟
    """
    # 检查是否被限流
    is_blocked, remaining = rate_limiter.is_blocked(user.id, db)
    if is_blocked:
        return JSONResponse(
            status_code=429,
            content={
                "status": "error",
                "error_code": "RATE_LIMITED",
                "error_message": f"操作过于频繁，请 {remaining} 秒后重试",
                "retry_after": remaining,
            }
        )

    service = MasterpieceService(db)
    result = await service.recognize_dish(request.image_url, user.id)

    # 如果是业务错误，记录失败
    if result.status == "error":
        blocked, remaining = rate_limiter.record_failure(user.id, db)
        if blocked:
            return JSONResponse(
                status_code=429,
                content={
                    "status": "error",
                    "error_code": "RATE_LIMITED",
                    "error_message": f"错误次数过多，请 {remaining} 秒后重试",
                    "retry_after": remaining,
                }
            )
        return JSONResponse(
            status_code=200,
            content={
                "status": "error",
                "error_code": result.error_code,
                "error_message": result.error_message,
            }
        )

    # 成功时清除失败记录并返回
    rate_limiter.record_success(user.id, db)

    # 成功时返回标准格式
    response_data = result.model_dump(exclude={"status", "error_code", "error_message"})
    return {
        "status": "success",
        "task_id": result.task_id,  # 任务ID（识别成功时自动创建）
        "data": response_data,
    }


# ============== 配置管理 ==============

@router.get(
    "/config",
    response_model=MasterpieceConfigResponse,
    summary="获取功能配置",
    description="获取大师成相功能配置（Admin）",
)
async def get_config(
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """获取大师成相功能配置（Admin）"""
    try:
        service = MasterpieceService(db)
        return await service.get_masterpiece_config()
    except Exception as e:
        logger.error(f"获取配置失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取配置失败，请稍后重试",
        )


@router.put(
    "/config",
    response_model=MasterpieceConfigResponse,
    summary="保存功能配置",
    description="保存大师成相功能配置（Admin）",
)
async def update_config(
    request: MasterpieceConfigUpdate,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """保存大师成相功能配置（Admin）"""
    try:
        service = MasterpieceService(db)
        return await service.update_masterpiece_config(request)
    except Exception as e:
        logger.error(f"保存配置失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="保存配置失败，请稍后重试",
        )


# ============== 任务生成 ==============

@router.post(
    "/tasks/{task_id}/generate",
    response_model=TaskGenerateResponse,
    summary="触发生成图片",
    description="根据选择的背景图生成图片（第二步）",
)
async def generate_task_images(
    task_id: str,
    request: TaskGenerateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    触发生成图片

    - **task_id**: 任务 ID
    - **selected_background_indices**: 选择的背景图索引列表
    """
    try:
        service = MasterpieceService(db)
        task_status, total_count, _ = await service.generate_images(
            task_id=task_id,
            user_id=user.id,
            selected_background_indices=request.selected_background_indices,
        )
        return TaskGenerateResponse(
            task_id=task_id,
            status=task_status,
            message="已加入生成队列",
            total_images=total_count,
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"生成图片失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成图片失败，请稍后重试",
        )


# ============== 步骤确认 ==============

@router.post(
    "/tasks/{task_id}/confirm",
    response_model=ConfirmStepResponse,
    summary="确认步骤",
    description="用户确认选择背景图并继续到生成步骤（matching → generating）",
)
async def confirm_task_step(
    task_id: str,
    request: ConfirmStepRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    确认步骤

    - **task_id**: 任务 ID
    - **selected_background_id**: 选中的背景图 ID
    - **selected_background_index**: 选中的背景图索引
    """
    try:
        service = MasterpieceService(db)
        task, selected_background_url = await service.confirm_step(
            task_id=task_id,
            user_id=user.id,
            selected_background_id=request.selected_background_id,
            selected_background_index=request.selected_background_index,
        )
        return ConfirmStepResponse(
            task_id=task_id,
            status=task.status,
            message="已确认，正在生成图片",
            selected_background_url=selected_background_url,
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"确认步骤失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="确认步骤失败，请稍后重试",
        )


# ============== 消费确认 ==============

@router.post(
    "/tasks/{task_id}/consume",
    response_model=MasterpieceConsumeResponse,
    summary="确认消费",
    description="确认消费，扣除积分（第三步）",
)
async def consume_task(
    task_id: str,
    request: MasterpieceConsumeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    确认消费

    - **task_id**: 任务 ID
    - **selected_indices**: 选择的图片索引列表
    - **want_hd**: 是否选择高清版
    """
    try:
        service = MasterpieceService(db)
        return await service.consume_task(task_id, user.id, request)
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"消费确认失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="消费确认失败，请稍后重试",
        )


# ============== 任务审核 ==============

@router.get(
    "/tasks/pending-audit",
    response_model=PendingAuditTaskResponse,
    summary="获取待审核任务列表",
    description="获取所有待审核的任务列表（Admin）",
)
async def get_pending_audit_tasks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    获取待审核任务列表（Admin）

    - **page**: 页码
    - **page_size**: 每页数量
    """
    try:
        service = MasterpieceService(db)
        tasks, total = await service.get_pending_audit_tasks(page=page, page_size=page_size)
        return PendingAuditTaskResponse(
            tasks=[task_to_response(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
        )
    except Exception as e:
        logger.error(f"获取待审核任务列表失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取待审核任务列表失败，请稍后重试",
        )


@router.post(
    "/tasks/{task_id}/audit",
    response_model=AuditTaskResponse,
    summary="审核任务",
    description="审核任务（通过/拒绝）（Admin）",
)
async def audit_task(
    task_id: str,
    request: AuditTaskRequest,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    审核任务（Admin）

    - **task_id**: 任务 ID
    - **action**: 审核动作 (approve=通过, reject=拒绝)
    - **reason**: 拒绝原因（拒绝时必填）
    """
    try:
        service = MasterpieceService(db)
        await service.audit_task(task_id=task_id, action=request.action, reason=request.reason)
        return AuditTaskResponse(
            success=True,
            message="审核完成",
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"审核任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="审核任务失败，请稍后重试",
        )