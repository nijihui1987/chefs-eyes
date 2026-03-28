"""智能成片服务模块

拆分后的服务结构：
- dish_recognition_service: 菜品识别（调用 DashScope VL）
- background_matching_service: 背景匹配（调用 Qdrant）
- image_generation_service: 图片生成（调用 Volc Ark）
- consumption_service: 消费扣费（调用 Balance Service）
- workflow_service: 主编排服务（整合上面4个）
- service: 状态机服务（主编排的状态机封装）
- worker: 任务步骤处理器（事件驱动/定时调用）
"""

from app.services.smart_slice.dish_recognition_service import DishRecognitionService
from app.services.smart_slice.background_matching_service import BackgroundMatchingService
from app.services.smart_slice.image_generation_service import SmartSliceImageGenerationService
from app.services.smart_slice.consumption_service import ConsumptionService
from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
from app.services.smart_slice.service import SmartSliceService, get_smart_slice_service
from app.services.smart_slice.worker import (
    process_task_step,
    process_recognizing,
    process_matching,
    process_generating,
    confirm_step,
    TaskCreatedEvent,
    StepConfirmedEvent,
    GenerationCompletedEvent,
    dispatch_event,
)

__all__ = [
    # 子服务
    "DishRecognitionService",
    "BackgroundMatchingService",
    "SmartSliceImageGenerationService",
    "ConsumptionService",
    "SmartSliceWorkflowService",
    # 状态机服务
    "SmartSliceService",
    "get_smart_slice_service",
    # 步骤处理器
    "process_task_step",
    "process_recognizing",
    "process_matching",
    "process_generating",
    "confirm_step",
    # 事件
    "TaskCreatedEvent",
    "StepConfirmedEvent",
    "GenerationCompletedEvent",
    "dispatch_event",
]