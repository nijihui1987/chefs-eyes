"""图片生成服务（异步队列）"""
import asyncio
import logging
from collections import defaultdict
from typing import Optional

from sqlalchemy.orm import Session

from app.models.smart_slice import SmartSliceTaskStatus
from app.repositories.smart_slice_repository import SmartSliceRepository
from app.services.vision.image_generation_service import ImageGenerationService

logger = logging.getLogger(__name__)


class GenerationService:
    """图片生成服务（异步队列）"""

    # 并发控制
    MAX_CONCURRENT_TASKS = 5      # 全局最多 5 个并发
    MAX_USER_CONCURRENT = 2       # 每用户最多 2 个并发

    def __init__(self, db: Session):
        self.db = db

    async def process_generate_task(
        self,
        task_id: str,
        user_id: int,
        selected_background_urls: list[str],
        dish_name: str,
    ) -> None:
        """使用 asyncio.gather 并发生成"""
        from app.services.masterpiece_service import MasterpieceService

        # 获取信号量
        async with _global_semaphore:
            user_semaphore = get_user_semaphore(user_id)
            async with user_semaphore:
                await self._do_generate(
                    task_id=task_id,
                    user_id=user_id,
                    selected_background_urls=selected_background_urls,
                    dish_name=dish_name,
                )

    async def _do_generate(
        self,
        task_id: str,
        user_id: int,
        selected_background_urls: list[str],
        dish_name: str,
    ) -> None:
        """实际执行生成（异步）"""
        from app.core.database import SessionLocal

        logger.info(f"[生成器] _do_generate 被调用, task_id={task_id}, user_id={user_id}, backgrounds数量={len(selected_background_urls)}")

        # 创建新的数据库 session 确保线程/协程安全
        db = SessionLocal()
        try:
            # 重新从数据库加载任务
            masterpiece_repo = MasterpieceRepository(db)
            task = masterpiece_repo.get_by_id_or_none(task_id)

            if not task:
                logger.warning(f"[生成器] Task {task_id} not found in database")
                return

            # 安全检查：如果任务状态不是 GENERATING，说明已经被处理过或有其他问题，跳过
            if task.status != MasterpieceTaskStatus.GENERATING.value:
                logger.warning(f"[生成器] Task {task_id} status is {task.status}, expected GENERATING. Skipping.")
                return

            logger.info(f"[生成器] Task {task_id} 开始处理, dish_name={dish_name}")

            # 更新总进度
            total = len(selected_background_urls)
            task.set_generation_progress(0, total)
            task.status = MasterpieceTaskStatus.GENERATING.value
            db.commit()

            # 获取原始菜品图片URL（第一参考图）
            original_image_url = task.image_url

            # 从配置读取生成提示词
            from app.services.smart_slice_service import SmartSliceService
            ms = SmartSliceService(db)
            config = await ms.get_masterpiece_config()
            # 优先使用配置的生成提示词模板，如果没有则使用默认值
            generate_prompt_template = getattr(config, 'generate_prompt', None) or "专业美食摄影，{dish_name}，暖色调，精美摆盘，高清细节"
            prompt = generate_prompt_template.format(dish_name=dish_name)

            # 构建生成任务
            tasks = [
                self._generate_single_image(
                    task_id=task_id,
                    user_id=user_id,
                    index=i,
                    dish_url=original_image_url,  # 第一参考图：原始菜品图
                    bg_url=bg_url,               # 第二参考图：背景图
                    prompt=prompt
                )
                for i, bg_url in enumerate(selected_background_urls)
            ]

            # 并发生成
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # 处理结果
            success_count = 0
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    task.update_generated_image_status(i, None, "failed", "生成失败")
                    logger.error(f"Task {task_id} image {i} failed: {result}")
                elif result.get("url"):
                    task.update_generated_image_status(i, result["url"], "success")
                    success_count += 1
                    logger.info(f"Task {task_id} image {i} success: {result['url']}")
                else:
                    task.update_generated_image_status(i, None, "failed", "未知错误")

            # 同时更新 generated_images（简单列表，保持向后兼容）
            # 按照索引顺序收集所有成功的图片
            all_success_urls = [
                img["url"] for img in task.get_generated_images_detail()
                if img.get("status") == "success" and img.get("url")
            ]
            task.set_generated_images(all_success_urls)

            # 更新进度为完成
            task.set_generation_progress(total, total, "生成完成")

            # 更新最终状态
            if success_count > 0:
                task.status = MasterpieceTaskStatus.PENDING_CONSUME.value
                logger.info(f"Task {task_id} partially succeeded: {success_count}/{total} images")
            else:
                task.status = MasterpieceTaskStatus.FAILED.value
                task.error_message = "所有图片生成失败"
                logger.error(f"Task {task_id} completely failed: 0/{total} images")

            db.commit()

        except Exception as e:
            db.rollback()
            logger.error(f"Task {task_id} generate error: {e}")
            raise
        finally:
            db.close()

    async def _generate_single_image(
        self,
        task_id: str,
        user_id: int,
        index: int,
        dish_url: str,
        bg_url: str,
        prompt: str,
    ) -> dict:
        """生成单张图片

        Args:
            task_id: 任务ID
            user_id: 用户ID
            index: 图片索引
            dish_url: 原始菜品图URL（第一参考图）
            bg_url: 背景图URL（第二参考图）
            prompt: 生成提示词
        """
        try:
            from app.schemas.vision import ImageGenerateRequest

            # 使用 ImageGenerationService 生成图片
            image_gen_service = ImageGenerationService()

            # 构建多参考图提示词
            # 第一参考图：原始菜品图
            # 第二参考图：背景图
            multi_ref_prompt = f"{prompt}\n\n[参考图1: 原始菜品图] [参考图2: 背景图]"
            logger.info(f"Task {task_id} image {index} prompt: {multi_ref_prompt}")
            logger.info(f"Task {task_id} image {index} dish_url: {dish_url}")
            logger.info(f"Task {task_id} image {index} bg_url: {bg_url}")

            request = ImageGenerateRequest(
                prompt=multi_ref_prompt,
                image=[dish_url, bg_url],  # 多参考图：[原始菜品图, 背景图]
                size="2304x1728",  # 4:3 比例 (最少 2304x1728=3686400 像素满足方舟要求)
                watermark=False,
            )
            logger.info(f"Task {task_id} image {index} 开始调用方舟API...")
            logger.info(f"Task {task_id} image {index} prompt: {multi_ref_prompt[:200]}...")
            logger.info(f"Task {task_id} image {index} dish_url: {dish_url[:100]}...")
            logger.info(f"Task {task_id} image {index} bg_url: {bg_url[:100]}...")
            result = await image_gen_service.generate_image(request)
            logger.info(f"Task {task_id} image {index} API返回: {result}")

            # 方舟 API 是同步返回的，直接获取 images
            logger.info(f"Task {task_id} image {index} API result: {result}")
            if result.images and result.images[0].url:
                logger.info(f"Task {task_id} image {index} SUCCESS: {result.images[0].url}")
                return {
                    "index": index,
                    "url": result.images[0].url,
                    "status": "success"
                }
            else:
                logger.warning(f"Task {task_id} image {index} FAILED: no image in result")
                return {
                    "index": index,
                    "url": None,
                    "status": "failed",
                    "error": "未返回有效图片"
                }

        except Exception as e:
            logger.error(f"Task {task_id} image {index} exception: {e}")
            return {
                "index": index,
                "url": None,
                "status": "failed",
                "error": str(e)
            }


# 全局信号量
_global_semaphore: asyncio.Semaphore = asyncio.Semaphore(5)
_user_semaphores: dict[int, asyncio.Semaphore] = defaultdict(lambda: asyncio.Semaphore(2))


def get_user_semaphore(user_id: int) -> asyncio.Semaphore:
    """获取用户的信号量"""
    return _user_semaphores[user_id]
