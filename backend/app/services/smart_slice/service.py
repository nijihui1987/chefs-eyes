"""智能成片状态机服务

状态流程：
CREATED → PENDING → PROCESSING(recognizing) → PROCESSING(matching) → PROCESSING(generating) → COMPLETED

步骤说明：
1. recognizing (自动): 调用 DashScope VL 识别菜品
2. matching (自动): 根据识别结果匹配背景图，使用 Qdrant 向量检索
3. generating (需要用户确认): 用户选择背景图后确认，调用 Volc Ark 生成图片
"""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError, NotFoundError
from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.repositories.smart_slice_repository import SmartSliceRepository
from app.schemas.smart_slice import SmartSliceTaskCreate
from app.services.smart_slice.dish_recognition_service import DishRecognitionService
from app.services.smart_slice.background_matching_service import BackgroundMatchingService
from app.services.smart_slice.image_generation_service import SmartSliceImageGenerationService
from app.services.smart_slice.consumption_service import ConsumptionService

logger = logging.getLogger(__name__)


class SmartSliceService:
    """智能成片状态机服务

    协调各个子服务完成状态转换：
    - recognizing: 调用 DishRecognitionService
    - matching: 调用 BackgroundMatchingService
    - generating: 调用 SmartSliceImageGenerationService
    """

    def __init__(self, db: Session):
        self.db = db
        self.repo = SmartSliceRepository(db)
        self._dish_recognition_service = DishRecognitionService(db)
        self._background_matching_service = BackgroundMatchingService(db)
        self._image_generation_service = SmartSliceImageGenerationService(db)
        self._consumption_service = ConsumptionService(db)

    async def create_task(
        self,
        user_id: int,
        image_url: str,
        style: Optional[str] = None,
    ) -> str:
        """创建任务，返回 task_id

        Args:
            user_id: 用户 ID
            image_url: 菜品图片 URL
            style: 风格（可选）

        Returns:
            str: 任务 ID
        """
        # 1. 上传图片到存储（如果需要）
        # 目前 image_url 已经是 OSS URL，直接使用

        # 2. 创建任务
        task = self.repo.create(
            user_id=user_id,
            image_url=image_url,
            dish_name="",  # 先留空，recognizing 后更新
            recognized_items=[],
        )

        # 3. 触发 recognizing 步骤
        await self.execute_step(task.id, "recognizing")

        return task.id

    async def execute_step(self, task_id: str, step: str) -> None:
        """执行指定步骤

        Args:
            task_id: 任务 ID
            step: 步骤名称 (recognizing/matching/generating)
        """
        if step == "recognizing":
            await self._execute_recognizing(task_id)
        elif step == "matching":
            await self._execute_matching(task_id)
        elif step == "generating":
            await self._execute_generating(task_id)
        else:
            raise ValidationError(f"Unknown step: {step}")

    async def _execute_recognizing(self, task_id: str) -> None:
        """识别菜品

        1. 获取任务图片
        2. 调用 DashScope VL
        3. 更新任务数据（dish_name, recognized_items, recognized_data）
        4. 自动推进到 matching
        """
        task = self.repo.get_by_id_or_none(task_id)
        if not task:
            raise NotFoundError(f"Task {task_id} not found")

        # 更新状态为 recognizing
        task = self.repo.update_status(
            task_id=task_id,
            status=SmartSliceTaskStatus.RECOGNIZING.value,
        )

        try:
            # 调用 DashScope VL 进行菜品识别
            result = await self._dish_recognition_service.recognize_dish(
                image_url=task.image_url,
                user_id=None,  # 不自动创建任务
            )

            if result.status == "error":
                # 识别失败，标记任务失败
                self.repo.update_status(
                    task_id=task_id,
                    status=SmartSliceTaskStatus.FAILED.value,
                    error_message=result.error_message,
                )
                return

            # 更新任务数据
            task.dish_name = result.dish_name or "未知菜品"
            task.set_recognized_items(result.main_ingredients or [])

            # 保存完整识别结果到 recognized_data
            recognized_data = {
                "dish_name": result.dish_name,
                "business_type": result.business_type,
                "cuisine_type": result.cuisine_type,
                "main_ingredients": result.main_ingredients or [],
                "cooking_method": result.cooking_method,
                "description": result.description,
                "photo_tips": result.photo_tips,
                "search_text": result.search_text,
            }
            task.set_recognized_data(recognized_data)
            self.db.flush()

            # 自动推进到 matching
            await self.execute_step(task_id, "matching")

        except Exception as e:
            logger.error(f"Recognizing failed for task {task_id}: {e}")
            self.repo.update_status(
                task_id=task_id,
                status=SmartSliceTaskStatus.FAILED.value,
                error_message=f"识别失败: {str(e)}",
            )

    async def _execute_matching(self, task_id: str) -> None:
        """匹配背景

        1. 获取识别结果
        2. 生成 embedding
        3. 查询 Qdrant
        4. 更新 step_data (背景候选列表)
        """
        task = self.repo.get_by_id_or_none(task_id)
        if not task:
            raise NotFoundError(f"Task {task_id} not found")

        # 更新状态为 matching
        task = self.repo.update_status(
            task_id=task_id,
            status=SmartSliceTaskStatus.MATCHING.value,
        )

        try:
            # 获取识别结果
            recognized_data = task.get_recognized_data()
            dish_name = recognized_data.get("dish_name", task.dish_name)
            recognized_items = recognized_data.get("main_ingredients", [])

            # 获取配置中的背景图数量
            from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
            workflow_service = SmartSliceWorkflowService(self.db)
            config = await workflow_service.get_smart_slice_config()
            limit = config.background_count_x

            # 调用背景匹配服务
            from app.schemas.smart_slice import BackgroundMatchRequest
            match_request = BackgroundMatchRequest(
                dish_name=dish_name,
                recognized_items=recognized_items,
                limit=limit,
            )
            match_result = await self._background_matching_service.match_background(match_request)

            # 更新背景图信息到 recognized_data
            recognized_data = task.get_recognized_data()
            recognized_data["background_urls"] = [bg.url for bg in match_result.backgrounds]
            recognized_data["background_scores"] = [bg.score for bg in match_result.backgrounds]
            task.set_recognized_data(recognized_data)

            # 根据检索结果设置状态
            if match_result.backgrounds:
                # 有背景图，设置为待选择
                self.repo.update_status(
                    task_id=task_id,
                    status=SmartSliceTaskStatus.PENDING_SELECT.value,
                )
            else:
                # 没有找到匹配的背景图
                self.repo.update_status(
                    task_id=task_id,
                    status=SmartSliceTaskStatus.FAILED.value,
                    error_message="未找到匹配的背景图",
                )

        except Exception as e:
            logger.error(f"Matching failed for task {task_id}: {e}")
            self.repo.update_status(
                task_id=task_id,
                status=SmartSliceTaskStatus.FAILED.value,
                error_message=f"背景匹配失败: {str(e)}",
            )

    async def _execute_generating(self, task_id: str) -> None:
        """生成图片

        1. 获取选中的背景
        2. 调用 Volc Ark
        3. 保存结果
        4. 标记任务完成
        """
        task = self.repo.get_by_id_or_none(task_id)
        if not task:
            raise NotFoundError(f"Task {task_id} not found")

        # 获取选中的背景图 URL
        selected_backgrounds = task.get_selected_backgrounds()
        if not selected_backgrounds:
            raise ValidationError("没有选中的背景图，请先选择背景图")

        # 更新状态为 generating
        task = self.repo.update_status(
            task_id=task_id,
            status=SmartSliceTaskStatus.GENERATING.value,
        )

        try:
            # 调用图片生成服务
            await self._image_generation_service.process_generate_task(
                task_id=task_id,
                user_id=task.user_id,
                selected_background_urls=selected_backgrounds,
                dish_name=task.dish_name,
            )

        except Exception as e:
            logger.error(f"Generating failed for task {task_id}: {e}")
            self.repo.update_status(
                task_id=task_id,
                status=SmartSliceTaskStatus.FAILED.value,
                error_message=f"图片生成失败: {str(e)}",
            )

    async def confirm_step(self, task_id: str, step: str) -> None:
        """确认步骤完成（用于需要用户确认的步骤）

        Args:
            task_id: 任务 ID
            step: 步骤名称
        """
        if step == "generating":
            # 用户确认后，任务进入 PENDING_CONSUME 状态，等待消费确认
            self.repo.update_status(
                task_id=task_id,
                status=SmartSliceTaskStatus.PENDING_CONSUME.value,
            )
        else:
            raise ValidationError(f"Step {step} does not require confirmation")

    async def get_task(self, task_id: str, user_id: int) -> SmartSliceTask:
        """获取任务详情

        Args:
            task_id: 任务 ID
            user_id: 用户 ID

        Returns:
            SmartSliceTask: 任务对象
        """
        return self.repo.get_by_id_and_user(task_id, user_id)

    async def get_task_for_polling(self, task_id: str) -> SmartSliceTask:
        """获取任务详情（轮询用，不校验用户）

        Args:
            task_id: 任务 ID

        Returns:
            SmartSliceTask: 任务对象
        """
        return self.repo.get_by_id_for_polling(task_id)

    def get_step_from_status(self, status: str) -> Optional[str]:
        """从状态获取当前步骤

        Args:
            status: 任务状态

        Returns:
            Optional[str]: 步骤名称
        """
        status_to_step = {
            SmartSliceTaskStatus.PENDING.value: "pending",
            SmartSliceTaskStatus.RECOGNIZING.value: "recognizing",
            SmartSliceTaskStatus.MATCHING.value: "matching",
            SmartSliceTaskStatus.GENERATING.value: "generating",
            SmartSliceTaskStatus.PENDING_SELECT.value: "pending_select",
            SmartSliceTaskStatus.PENDING_CONSUME.value: "pending_consume",
            SmartSliceTaskStatus.ENHANCING.value: "enhancing",
            SmartSliceTaskStatus.DONE.value: "done",
            SmartSliceTaskStatus.FAILED.value: "failed",
        }
        return status_to_step.get(status)


# 全局获取服务实例的工厂函数
def get_smart_slice_service(db: Session) -> SmartSliceService:
    """获取 SmartSliceService 实例

    Args:
        db: 数据库会话

    Returns:
        SmartSliceService: 服务实例
    """
    return SmartSliceService(db)