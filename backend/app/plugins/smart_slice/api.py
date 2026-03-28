"""智能成片插件 API 路由

提供插件化的 API 接口，前缀: /api/plugins/smart_slice
"""
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.exceptions import NotFoundError, ValidationError
from app.models.user import User

from .schema import (
    SmartSliceTaskCreate,
    SmartSliceTaskResponse,
    ConfirmStepRequest,
    ConfirmStepResponse,
    PluginConfigResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/plugins/smart_slice", tags=["smart-slice-plugin"])


def task_to_plugin_response(task) -> SmartSliceTaskResponse:
    """将任务模型转换为插件 API 响应格式"""
    # 获取当前步骤
    step = "recognizing"
    step_data = {}
    result = None

    if task.status in ["pending_select", "selected", "generating", "generated"]:
        step = "matching"
        recognized_data = task.get_recognized_data()
        step_data = {
            "backgrounds": recognized_data.get("background_urls", []) if recognized_data else [],
            "scores": recognized_data.get("background_scores", []) if recognized_data else [],
        }
    elif task.status in ["enhancing", "completed"]:
        step = "generating"
        step_data = {
            "generated_images": task.get_generated_images(),
        }
        if task.status == "completed":
            result = {
                "images": task.get_selected_images(),
                "hd_images": task.get_hd_images(),
            }

    return SmartSliceTaskResponse(
        task_id=task.id,
        status=task.status,
        step=step,
        step_data=step_data,
        result=result,
    )


@router.post("/tasks", response_model=SmartSliceTaskResponse, summary="创建任务")
async def create_task(
    request: SmartSliceTaskCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    创建大师成相任务

    - **image_url**: 原始菜品图片 URL
    - **style**: 风格选择（可选）

    创建任务时会自动执行菜品识别和背景匹配
    """
    try:
        from app.schemas.smart_slice import SmartSliceTaskCreate as ServiceTaskCreate
        from app.services.smart_slice_service import SmartSliceService

        service = SmartSliceService(db)
        service_request = ServiceTaskCreate(
            image_url=request.image_url,
            dish_name="",  # 将由识别服务填充
            recognized_items=[],
        )

        # 识别菜品
        dish_result = await service.recognize_dish(request.image_url, user.id)

        if dish_result.status == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=dish_result.error_message or "菜品识别失败",
            )

        # 使用识别结果创建任务
        service_request.dish_name = dish_result.dish_name or "未知菜品"
        service_request.recognized_items = dish_result.main_ingredients or []

        task, backgrounds = await service.create_task(user.id, service_request)

        # 返回插件格式的响应
        return SmartSliceTaskResponse(
            task_id=task.id,
            status=task.status,
            step="matching",
            step_data={
                "backgrounds": [bg.url for bg in backgrounds],
                "dish_name": service_request.dish_name,
            },
            result=None,
        )
    except HTTPException:
        raise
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
        logger.error(f"创建任务失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建任务失败，请稍后重试",
        )


@router.get("/tasks/{task_id}", response_model=SmartSliceTaskResponse, summary="获取任务详情")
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
        from app.services.smart_slice_service import SmartSliceService

        service = SmartSliceService(db)
        task = await service.get_task(task_id, user.id)
        return task_to_plugin_response(task)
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


@router.post("/tasks/{task_id}/confirm", response_model=ConfirmStepResponse, summary="确认步骤")
async def confirm_step(
    task_id: str,
    request: ConfirmStepRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    确认步骤

    - **task_id**: 任务 ID
    - **selected_background_id**: 选中的背景图 ID

    用户在匹配步骤选择背景图后调用此接口确认
    """
    try:
        from app.services.smart_slice_service import SmartSliceService
        from app.models.masterpiece import SmartSliceTaskStatus

        service = SmartSliceService(db)
        task = await service.get_task(task_id, user.id)

        # 验证任务状态
        if task.status != SmartSliceTaskStatus.PENDING_SELECT.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"当前任务状态不允许确认，状态: {task.status}",
            )

        # 获取背景图索引
        recognized_data = task.get_recognized_data()
        background_urls = recognized_data.get("background_urls", [])

        try:
            # selected_background_id 应该是背景图 URL 或索引
            if request.selected_background_id.isdigit():
                bg_index = int(request.selected_background_id)
                if bg_index < 0 or bg_index >= len(background_urls):
                    raise ValueError("无效的背景图索引")
                selected_indices = [bg_index]
            else:
                # 假设是 URL，找到对应索引
                bg_index = background_urls.index(request.selected_background_id)
                selected_indices = [bg_index]
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的背景图 ID",
            )

        # 触发生成
        status_result, total_count, _ = await service.generate_images(
            task_id=task_id,
            user_id=user.id,
            selected_background_indices=selected_indices,
        )

        return ConfirmStepResponse(
            task_id=task_id,
            status=status_result,
            step="generating",
            message=f"已加入生成队列，共 {total_count} 张图片",
        )
    except HTTPException:
        raise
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


@router.get("/config", response_model=PluginConfigResponse, summary="获取插件配置")
async def get_config(
    db: Session = Depends(get_db),
):
    """获取插件配置"""
    try:
        from app.services.smart_slice_service import SmartSliceService

        service = SmartSliceService(db)
        config = await service.get_masterpiece_config()

        return PluginConfigResponse(
            plugin_id="smart_slice",
            plugin_name="智能成片",
            version="1.0.0",
            steps=[
                {
                    "id": "recognizing",
                    "name": "识别菜品",
                    "auto": True,
                    "description": "AI 识别上传的菜品照片",
                },
                {
                    "id": "matching",
                    "name": "匹配背景",
                    "auto": True,
                    "description": "AI 匹配最合适的背景图",
                    "requires_confirm": True,
                },
                {
                    "id": "generating",
                    "name": "生成图片",
                    "auto": False,
                    "description": "AI 生成最终的专业级营销素材",
                    "requires_confirm": True,
                },
            ],
            config={
                "subtitle": config.subtitle,
                "system_prompt": config.system_prompt,
                "user_template": config.user_template,
                "background_count_x": config.background_count_x,
                "select_count_max": config.select_count_max,
                "generate_prompt": config.generate_prompt,
                "watermark_enabled": config.watermark_enabled,
                "coin_cost_per_image": config.coin_cost_per_image,
                "max_select_output": config.max_select_output,
            },
        )
    except Exception as e:
        logger.error(f"获取插件配置失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取插件配置失败，请稍后重试",
        )