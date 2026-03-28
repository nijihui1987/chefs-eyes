"""大师成相任务队列服务"""

import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Callable, Optional
from asyncio import Task as AsyncioTask

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.repositories.smart_slice_repository import SmartSliceRepository

logger = logging.getLogger(__name__)


class TaskType(str, Enum):
    """任务类型"""
    GENERATE = "generate"  # 图片生成
    HD_ENHANCE = "hd_enhance"  # 高清增强


@dataclass
class QueueConfig:
    """队列配置"""
    poll_interval: float = 2.0  # 轮询间隔（秒）
    max_retries: int = 3  # 最大重试次数
    retry_delay: float = 5.0  # 重试延迟（秒）
    batch_size: int = 10  # 每次处理的批次数


class TaskQueueService:
    """大师成相任务队列服务

    特性：
    - 轮询间隔：默认2秒检查一次新任务
    - 断线重连：自动重连数据库
    - 失败重试：最多重试3次，间隔5秒
    - 独立队列：生成任务和高清任务分开处理
    """

    _instance: Optional["TaskQueueService"] = None
    _running_tasks: dict[str, AsyncioTask] = {}

    def __init__(self):
        self._running = False
        self._paused = False
        self._generate_queue: asyncio.Queue = asyncio.Queue()
        self._hd_queue: asyncio.Queue = asyncio.Queue()
        self._config = QueueConfig()
        self._db_session: Optional[Session] = None
        # 跟踪正在处理的任务，防止重复处理
        self._processing_tasks: set[str] = set()

    @classmethod
    def get_instance(cls) -> "TaskQueueService":
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = TaskQueueService()
        return cls._instance

    def is_running(self) -> bool:
        """检查队列服务是否运行中"""
        return self._running and not self._paused

    async def start(self) -> None:
        """启动队列服务"""
        if self._running:
            logger.warning("Task queue service is already running")
            return

        self._running = True
        self._paused = False
        logger.info("Starting masterpiece task queue service...")

        # 启动生成任务队列处理器
        generate_task = asyncio.create_task(self._process_generate_queue())
        self._running_tasks["generate"] = generate_task

        # 启动高清任务队列处理器
        hd_task = asyncio.create_task(self._process_hd_queue())
        self._running_tasks["hd"] = hd_task

        # 启动轮询任务
        poll_task = asyncio.create_task(self._poll_pending_tasks())
        self._running_tasks["poll"] = poll_task

        logger.info("Task queue service started successfully")

    async def stop(self) -> None:
        """停止队列服务"""
        self._running = False
        self._paused = True

        # 取消所有运行中的任务
        for name, task in self._running_tasks.items():
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        self._running_tasks.clear()
        logger.info("Task queue service stopped")

    async def pause(self) -> None:
        """暂停队列服务"""
        self._paused = True
        logger.info("Task queue service paused")

    async def resume(self) -> None:
        """恢复队列服务"""
        self._paused = False
        logger.info("Task queue service resumed")

    async def _get_db(self) -> Session:
        """获取数据库会话（带重试）"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 使用 context manager 获取新会话
                from app.core.database import SessionLocal
                return SessionLocal()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                logger.warning(f"Database connection failed, retrying... ({attempt + 1}/{max_retries})")
                await asyncio.sleep(1)

    async def _poll_pending_tasks(self) -> None:
        """轮询待处理任务"""
        while self._running:
            try:
                if self._paused:
                    await asyncio.sleep(self._config.poll_interval)
                    continue

                db = await self._get_db()
                try:
                    # 查询待处理的任务
                    # 注意：
                    # 1. GENERATING 状态已排除 - 已被 enqueue_task 加入队列
                    # 2. PENDING_SELECT 状态已排除 - 任务正在等待用户操作
                    # 3. PENDING_CONSUME 状态已排除 - 任务正在等待用户消费
                    # 只有通过 /generate 接口才会将 PENDING_SELECT -> GENERATING 并加入队列
                    masterpiece_repo = SmartSliceRepository(db)
                    pending_tasks = masterpiece_repo.get_pending_tasks(
                        [
                            SmartSliceTaskStatus.PENDING.value,
                            SmartSliceTaskStatus.RECOGNIZING.value,
                            SmartSliceTaskStatus.MATCHING.value,
                            SmartSliceTaskStatus.ENHANCING.value,
                        ],
                        self._config.batch_size
                    )

                    for task in pending_tasks:
                        # 跳过已经在处理中的任务
                        if task.id in self._processing_tasks:
                            continue

                        logger.info(f"[POLL DEBUG 1] Polling found task {task.id} with status {task.status}, selected_backgrounds={task.selected_backgrounds[:100] if task.selected_backgrounds and len(task.selected_backgrounds) > 100 else task.selected_backgrounds}...")
                        # 加入处理集合
                        self._processing_tasks.add(task.id)
                        # 根据任务状态分发到对应队列
                        if task.status == SmartSliceTaskStatus.ENHANCING.value:
                            await self._hd_queue.put(task)
                        else:
                            await self._generate_queue.put(task)
                        logger.info(f"[POLL DEBUG 2] Task {task.id} added to {'HD' if task.status == SmartSliceTaskStatus.ENHANCING.value else 'GENERATE'} queue")

                finally:
                    db.close()

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error polling pending tasks: {e}")
                await asyncio.sleep(5)  # 出错时等待更长时间

            await asyncio.sleep(self._config.poll_interval)

    async def _process_generate_queue(self) -> None:
        """处理生成任务队列"""
        while self._running:
            try:
                if self._paused:
                    await asyncio.sleep(self._config.poll_interval)
                    continue

                try:
                    task = await asyncio.wait_for(
                        self._generate_queue.get(),
                        timeout=self._config.poll_interval
                    )
                    logger.info(f"Popped task {task.id} from generate queue, queue size: {self._generate_queue.qsize()}")
                except asyncio.TimeoutError:
                    continue

                await self._process_task(task, TaskType.GENERATE)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing generate queue: {e}")
                await asyncio.sleep(1)

    async def _process_hd_queue(self) -> None:
        """处理高清增强队列"""
        while self._running:
            try:
                if self._paused:
                    await asyncio.sleep(self._config.poll_interval)
                    continue

                try:
                    task = await asyncio.wait_for(
                        self._hd_queue.get(),
                        timeout=self._config.poll_interval
                    )
                except asyncio.TimeoutError:
                    continue

                await self._process_task(task, TaskType.HD_ENHANCE)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing HD queue: {e}")
                await asyncio.sleep(1)

    async def _process_task(self, task: SmartSliceTask, task_type: TaskType) -> None:
        """处理单个任务（带重试）"""
        retries = 0
        last_error = None

        try:
            while retries <= self._config.max_retries:
                try:
                    db = await self._get_db()
                    try:
                        # 重新从数据库加载任务（确保最新状态）
                        masterpiece_repo = SmartSliceRepository(db)
                        db_task = masterpiece_repo.get_by_id_or_none(task.id)

                        if not db_task:
                            logger.warning(f"Task {task.id} not found in database, task type: {task_type}")
                            return

                        logger.info(f"[队列] Processing task {task.id} with type {task_type}, status={db_task.status}")

                        if task_type == TaskType.GENERATE:
                            await self._process_generate_task(db, db_task)
                        else:
                            await self._process_hd_task(db, db_task)

                        return  # 成功处理，退出重试循环

                    finally:
                        db.close()

                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    last_error = e
                    retries += 1
                    logger.warning(
                        f"Task {task.id} processing failed (attempt {retries}/{self._config.max_retries}): {e}"
                    )

                    if retries <= self._config.max_retries:
                        await asyncio.sleep(self._config.retry_delay)
                    else:
                        # 达到最大重试次数，更新任务状态为失败
                        await self._mark_task_failed(task.id, str(last_error))
        finally:
            # 处理完成后，从正在处理集合中移除
            self._processing_tasks.discard(task.id)

    async def _process_generate_task(self, db: Session, task: SmartSliceTask) -> None:
        """处理图片生成任务"""
        from app.services.generation_service import GenerationService

        logger.info(f"[QUEUE DEBUG 1] Processing generate task: {task.id}, status={task.status}")

        # 获取选中的背景图列表
        selected_backgrounds = task.get_selected_backgrounds()
        logger.info(f"[QUEUE DEBUG 2] Task {task.id} selected_backgrounds={selected_backgrounds}, count={len(selected_backgrounds)}")

        if not selected_backgrounds:
            logger.error(f"[QUEUE ERROR] Task {task.id} has no selected_backgrounds! recognized_data={task.recognized_data[:200] if task.recognized_data else 'None'}...")
            task.status = SmartSliceTaskStatus.FAILED.value
            task.error_message = "没有可用的背景图"
            db.commit()
            return

        # 使用 GenerationService 处理生成
        generation_service = GenerationService(db)
        try:
            await generation_service.process_generate_task(
                task_id=task.id,
                user_id=task.user_id,
                selected_background_urls=selected_backgrounds,
                dish_name=task.dish_name,
            )
            logger.info(f"Task {task.id} generation completed")
        except Exception as e:
            logger.error(f"Task {task.id} generation error: {e}")
            task.status = SmartSliceTaskStatus.FAILED.value
            task.error_message = str(e)
            db.commit()

    async def _process_hd_task(self, db: Session, task: SmartSliceTask) -> None:
        """处理高清增强任务"""
        from app.services.vision.image_enhancement_service import ImageEnhancementService
        from app.schemas.vision import ImageEnhanceRequest

        logger.info(f"Processing HD task: {task.id}")

        selected_images = task.get_selected_images()
        if not selected_images:
            raise ValueError("No selected images for HD enhancement")

        hd_images = []
        enhancement_service = ImageEnhancementService()
        for img_url in selected_images:
            try:
                # 提交高清增强任务
                request = ImageEnhanceRequest(
                    image_url=img_url,
                    resolution="4k"
                )
                response = await enhancement_service.enhance_image(request)

                # 轮询增强结果
                max_polls = 60  # 最多等待60秒
                for _ in range(max_polls):
                    await asyncio.sleep(1)
                    result = await enhancement_service.get_enhance_result(response.task_id)

                    if result.status == "done" and result.image:
                        hd_images.append(result.image.url)
                        break
                    elif result.status == "failed":
                        logger.warning(f"HD enhancement failed for {img_url}: {result}")
                        break

            except Exception as e:
                logger.warning(f"HD enhancement error for {img_url}: {e}")
                continue

        # 更新任务的高清图片
        if hd_images:
            task.set_hd_images(hd_images)
            logger.info(f"Task {task.id} HD enhancement completed: {len(hd_images)} images")

        # 如果所有图片都处理完成，更新状态
        if len(hd_images) == len(selected_images):
            task.status = SmartSliceTaskStatus.DONE.value
            task.completed_at = datetime.now()
        else:
            task.status = SmartSliceTaskStatus.PENDING_SELECT.value  # 部分失败，退回选择阶段

        db.commit()

        # 触发前端通知（通过 WebSocket 或 SSE）
        await self._notify_frontend(task.id, task.user_id, "hd_completed", {
            "task_id": task.id,
            "hd_images": hd_images,
            "status": task.status
        })

    async def _mark_task_failed(self, task_id: str, error_message: str) -> None:
        """标记任务失败"""
        try:
            db = await self._get_db()
            try:
                masterpiece_repo = SmartSliceRepository(db)
                task = masterpiece_repo.get_by_id_or_none(task_id)
                if task:
                    masterpiece_repo.update_status(task_id, SmartSliceTaskStatus.FAILED.value, error_message)
                    logger.error(f"Task {task_id} marked as failed: {error_message}")
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to mark task {task_id} as failed: {e}")

    async def _notify_frontend(self, task_id: str, user_id: int, event: str, data: dict) -> None:
        """通知前端任务状态变化

        目前通过 WebSocket 实现，暂未接入。如果前端支持 SSE，可在此扩展。
        """
        # TODO: 实现 WebSocket 通知
        # 或者通过 SSE (Server-Sent Events) 通知前端
        logger.info(f"Task {task_id} event {event}: {data}")

    # ============== 公共接口 ==============

    async def enqueue_task(self, task_id: str, task_type: TaskType) -> None:
        """将任务加入队列

        Args:
            task_id: 任务 ID
            task_type: 任务类型
        """
        # 如果任务已经在处理中，不重复加入
        if task_id in self._processing_tasks:
            logger.debug(f"Task {task_id} is already being processed, skipping enqueue")
            return

        db = await self._get_db()
        try:
            masterpiece_repo = SmartSliceRepository(db)
            task = masterpiece_repo.get_by_id_or_none(task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")

            logger.info(f"[ENQUEUE DEBUG 1] Task {task_id} being enqueued, status={task.status}, selected_backgrounds={task.selected_backgrounds[:100] if task.selected_backgrounds and len(task.selected_backgrounds) > 100 else task.selected_backgrounds}...")

            # 加入正在处理集合
            self._processing_tasks.add(task_id)

            if task_type == TaskType.HD_ENHANCE:
                await self._hd_queue.put(task)
            else:
                await self._generate_queue.put(task)

            logger.info(f"[ENQUEUE DEBUG 2] Task {task_id} enqueued to {task_type.value} queue, _processing_tasks size: {len(self._processing_tasks)}")
        finally:
            db.close()

    def get_queue_stats(self) -> dict:
        """获取队列统计信息"""
        return {
            "running": self._running,
            "paused": self._paused,
            "generate_queue_size": self._generate_queue.qsize(),
            "hd_queue_size": self._hd_queue.qsize(),
            "active_tasks": len(self._running_tasks),
        }


# 全局单例
task_queue_service = TaskQueueService.get_instance()