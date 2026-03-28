"""消费扣费服务

负责处理智能成片任务的消费确认和积分扣除
"""

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.repositories.smart_slice_repository import SmartSliceRepository
from app.schemas.smart_slice import SmartSliceConsumeRequest, SmartSliceConsumeResponse

logger = logging.getLogger(__name__)


class ConsumptionService:
    """消费扣费服务"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = SmartSliceRepository(db)

    async def consume_task(
        self,
        task_id: str,
        user_id: int,
        request: SmartSliceConsumeRequest,
    ) -> SmartSliceConsumeResponse:
        """
        确认消费，扣除积分

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            request: 消费请求

        Returns:
            SmartSliceConsumeResponse: 消费结果
        """
        task = self.repo.get_by_id_and_user(task_id, user_id)

        # 验证状态必须是 pending_consume
        if task.status == SmartSliceTaskStatus.DONE.value:
            raise ValidationError("任务已完成，无法重复消费")
        if task.status != SmartSliceTaskStatus.PENDING_CONSUME.value:
            raise ValidationError(f"当前状态不允许消费，状态: {task.status}")

        # 获取成功生成的图片
        generated_images_detail = task.get_generated_images_detail()
        success_images = task.get_success_images()

        if not success_images:
            raise ValidationError("没有可用于消费的成功图片")

        # 验证 selected_indices 对应的都是成功图片
        selected_images = []
        for idx in request.selected_indices:
            if idx < 0 or idx >= len(generated_images_detail):
                raise ValidationError(f"无效的图片索引: {idx}")
            img = generated_images_detail[idx]
            if img.get("status") != "success" or not img.get("url"):
                raise ValidationError(f"图片 {idx} 生成失败，无法消费")
            selected_images.append(img["url"])

        if not selected_images:
            raise ValidationError("请至少选择一张图片")

        # 获取配置并计算积分
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        config = await workflow_service.get_smart_slice_config()
        coin_cost = len(selected_images) * config.coin_cost_per_image

        # 扣费（生成成功后才扣）
        from app.services.balance_service import BalanceService
        balance_service = BalanceService(self.db)
        try:
            result = balance_service.consume(
                user_id=user_id,
                amount=coin_cost,
                description=f"智能成片任务 ({task_id})",
                feature="smart_slice",
            )
        except Exception as e:
            raise ValidationError(f"余额不足或扣费失败: {str(e)}")

        # 更新任务状态
        task.set_selected_images(selected_images)
        task.coin_cost = coin_cost
        task.status = SmartSliceTaskStatus.DONE.value
        task.completed_at = datetime.now()
        self.db.flush()

        # 自动入库到用户图库
        self._save_to_gallery(task, selected_images)

        return SmartSliceConsumeResponse(
            success=True,
            task_id=task_id,
            coin_cost=coin_cost,
            balance=result.balance,
            selected_images=selected_images,
            hd_task_id=None,
        )

    def _save_to_gallery(
        self,
        task: SmartSliceTask,
        selected_images: list[str],
    ) -> None:
        """
        将消费成功的图片自动入库到用户图库

        Args:
            task: 任务对象
            selected_images: 选中的图片 URL 列表
        """
        from app.repositories.gallery_repository import GalleryRepository

        gallery_repo = GalleryRepository(self.db)

        # 入库原始图
        gallery_repo.create(
            user_id=task.user_id,
            url=task.image_url,
            type="original",
            task_id=task.id,
            dish_name=task.dish_name,
        )

        # 入库选中的生成图
        for img_url in selected_images:
            gallery_repo.create(
                user_id=task.user_id,
                url=img_url,
                type="generated",
                task_id=task.id,
                dish_name=task.dish_name,
            )