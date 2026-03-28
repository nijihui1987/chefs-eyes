"""智能成片服务层（兼容层）

此文件保留用于向后兼容，新的实现位于 services/masterpiece/ 目录
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.smart_slice import SmartSliceTask
from app.schemas.smart_slice import (
    SmartSliceTaskCreate,
    SmartSliceTaskUpdate,
    SmartSliceTaskSelect,
    BackgroundMatchRequest,
    BackgroundMatchResponse,
    DishRecognizeResponse,
    SmartSliceConfigResponse,
    SmartSliceConfigUpdate,
    SmartSliceConsumeRequest,
    SmartSliceConsumeResponse,
    ConfirmStepRequest,
    AuditTaskRequest,
    AuditTaskResponse,
    PendingAuditTaskResponse,
)


class SmartSliceService:
    """智能成片服务层（兼容层）

    委托给 services/masterpiece/ 中的各个服务
    """

    def __init__(self, db: Session):
        self.db = db

    async def create_task(self, user_id: int, request: SmartSliceTaskCreate):
        """创建智能成片任务"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.create_task(user_id, request)

    async def get_task(self, task_id: str, user_id: int):
        """获取任务详情"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_task(task_id, user_id)

    async def get_task_for_polling(self, task_id: str):
        """获取任务详情（轮询用，不校验用户）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_task_for_polling(task_id)

    async def update_task(self, task_id: str, user_id: int, request: SmartSliceTaskUpdate):
        """更新任务信息并重新执行向量检索"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.update_task(task_id, user_id, request)

    async def get_tasks(self, user_id: int, status: str | None = None, page: int = 1, page_size: int = 20):
        """获取用户任务列表"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_tasks(user_id, status, page, page_size)

    async def select_images(self, task_id: str, user_id: int, request: SmartSliceTaskSelect):
        """提交图片选择"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.select_images(task_id, user_id, request)

    async def cancel_task(self, task_id: str, user_id: int) -> None:
        """删除任务（软删除）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.cancel_task(task_id, user_id)

    async def restore_task(self, task_id: str) -> None:
        """恢复任务（Admin）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.restore_task(task_id)

    async def match_background(self, request: BackgroundMatchRequest) -> BackgroundMatchResponse:
        """背景图匹配"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.match_background(request)

    async def update_task_status(self, task_id: str, status: str, error_message: str | None = None):
        """更新任务状态（供内部或任务队列调用）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.update_task_status(task_id, status, error_message)

    async def set_generated_images(self, task_id: str, images: list[str]):
        """设置生成的图片"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.set_generated_images(task_id, images)

    async def recognize_dish(self, image_url: str, user_id: int | None = None) -> DishRecognizeResponse:
        """菜品识别（第一步）"""
        from app.services.smart_slice.dish_recognition_service import DishRecognitionService
        dish_recognition_service = DishRecognitionService(self.db)
        return await dish_recognition_service.recognize_dish(image_url, user_id)

    async def get_masterpiece_config(self) -> SmartSliceConfigResponse:
        """获取智能成片功能配置"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_smart_slice_config()

    async def update_masterpiece_config(self, request: SmartSliceConfigUpdate) -> SmartSliceConfigResponse:
        """更新智能成片功能配置"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.update_smart_slice_config(request)

    async def generate_images(
        self,
        task_id: str,
        user_id: int,
        selected_background_indices: list[int],
    ) -> tuple[str, int, list[str]]:
        """触发生成（异步），立即返回"""
        from app.services.smart_slice.image_generation_service import SmartSliceImageGenerationService
        image_generation_service = SmartSliceImageGenerationService(self.db)
        return await image_generation_service.generate_images(task_id, user_id, selected_background_indices)

    async def confirm_step(
        self,
        task_id: str,
        user_id: int,
        selected_background_id: str,
        selected_background_index: int,
    ) -> tuple:
        """处理用户确认步骤（matching → generating）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.confirm_step(
            task_id=task_id,
            user_id=user_id,
            selected_background_id=selected_background_id,
            selected_background_index=selected_background_index,
        )

    async def consume_task(
        self,
        task_id: str,
        user_id: int,
        request: SmartSliceConsumeRequest,
    ) -> SmartSliceConsumeResponse:
        """确认消费，扣除积分"""
        from app.services.smart_slice.consumption_service import ConsumptionService
        consumption_service = ConsumptionService(self.db)
        return await consumption_service.consume_task(task_id, user_id, request)

    async def get_pending_audit_tasks(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple:
        """获取待审核任务列表（Admin）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_pending_audit_tasks(page=page, page_size=page_size)

    async def audit_task(
        self,
        task_id: str,
        action: str,
        reason: str | None = None,
    ) -> SmartSliceTask:
        """审核任务（Admin）"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.audit_task(task_id=task_id, action=action, reason=reason)