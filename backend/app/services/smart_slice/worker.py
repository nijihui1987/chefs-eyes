"""智能成片任务步骤处理器

用于事件驱动或定时调用的任务步骤处理

事件驱动：
- TaskCreatedEvent → 自动执行 recognizing
- StepConfirmedEvent → 执行 generating

Usage:
    # 事件驱动调用
    await process_task_step(task_id, "recognizing")

    # 定时轮询调用
    await process_task_step(task_id, "matching")
"""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.services.smart_slice.service import get_smart_slice_service

logger = logging.getLogger(__name__)


async def process_task_step(task_id: str, step: str) -> None:
    """处理任务步骤

    可被事件驱动或定时调用

    Args:
        task_id: 任务 ID
        step: 步骤名称 (recognizing/matching/generating)
    """
    db = SessionLocal()
    try:
        service = get_smart_slice_service(db)
        await service.execute_step(task_id, step)
        logger.info(f"Task {task_id} step '{step}' completed successfully")
    except Exception as e:
        logger.error(f"Task {task_id} step '{step}' failed: {e}", exc_info=True)
        raise
    finally:
        db.close()


async def process_recognizing(task_id: str) -> None:
    """处理识别步骤

    Args:
        task_id: 任务 ID
    """
    await process_task_step(task_id, "recognizing")


async def process_matching(task_id: str) -> None:
    """处理匹配步骤

    Args:
        task_id: 任务 ID
    """
    await process_task_step(task_id, "matching")


async def process_generating(task_id: str) -> None:
    """处理生成步骤

    Args:
        task_id: 任务 ID
    """
    await process_task_step(task_id, "generating")


async def confirm_step(task_id: str, step: str) -> None:
    """确认步骤完成

    Args:
        task_id: 任务 ID
        step: 步骤名称
    """
    db = SessionLocal()
    try:
        service = get_smart_slice_service(db)
        await service.confirm_step(task_id, step)
        logger.info(f"Task {task_id} step '{step}' confirmed")
    except Exception as e:
        logger.error(f"Task {task_id} step '{step}' confirmation failed: {e}", exc_info=True)
        raise
    finally:
        db.close()


class TaskEvent:
    """任务事件基类"""

    def __init__(self, task_id: str):
        self.task_id = task_id


class TaskCreatedEvent(TaskEvent):
    """任务创建事件

    触发 recognizing 步骤
    """

    @classmethod
    async def handle(cls, task_id: str) -> None:
        """处理任务创建事件

        Args:
            task_id: 任务 ID
        """
        logger.info(f"Handling TaskCreatedEvent for task {task_id}")
        await process_recognizing(task_id)


class StepConfirmedEvent(TaskEvent):
    """步骤确认事件

    用于用户确认后触发下一步骤
    """

    def __init__(self, task_id: str, step: str):
        super().__init__(task_id)
        self.step = step

    async def handle(self) -> None:
        """处理步骤确认事件

        根据步骤类型触发对应处理
        """
        logger.info(f"Handling StepConfirmedEvent for task {self.task_id}, step {self.step}")

        if self.step == "generating":
            # 用户已选择背景图，确认后触发生成
            await process_generating(self.task_id)
        elif self.step == "pending_select":
            # 用户已确认图片选择
            await confirm_step(self.task_id, "generating")
        else:
            logger.warning(f"Unknown step in StepConfirmedEvent: {self.step}")


class GenerationCompletedEvent(TaskEvent):
    """生成完成事件

    当图片生成完成后触发
    """

    @classmethod
    async def handle(cls, task_id: str) -> None:
        """处理生成完成事件

        Args:
            task_id: 任务 ID
        """
        logger.info(f"Handling GenerationCompletedEvent for task {task_id}")
        # 生成完成后，任务进入 PENDING_CONSUME 状态，等待用户消费确认
        await confirm_step(task_id, "generating")


# 事件处理器映射
EVENT_HANDLERS = {
    "TaskCreatedEvent": TaskCreatedEvent.handle,
    "StepConfirmedEvent": StepConfirmedEvent.handle,
    "GenerationCompletedEvent": GenerationCompletedEvent.handle,
}


async def dispatch_event(event_name: str, task_id: str, **kwargs) -> None:
    """分发任务事件

    Args:
        event_name: 事件名称
        task_id: 任务 ID
        **kwargs: 事件特定参数
    """
    handler = EVENT_HANDLERS.get(event_name)
    if not handler:
        logger.warning(f"Unknown event: {event_name}")
        return

    if event_name == "StepConfirmedEvent":
        await handler(task_id, **kwargs)
    else:
        await handler(task_id)