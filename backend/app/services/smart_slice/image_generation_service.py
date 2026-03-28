"""智能成片图片生成服务

负责调用 Volc Ark 模型生成图片
"""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.schemas.vision import ImageGenerateRequest

logger = logging.getLogger(__name__)


class SmartSliceImageGenerationService:
    """智能成片图片生成服务"""

    def __init__(self, db: Session):
        self.db = db

    async def generate_images(
        self,
        task_id: str,
        user_id: int,
        selected_background_indices: list[int],
    ) -> tuple[str, int, list[str]]:
        """
        触发生成（异步），立即返回

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            selected_background_indices: 选择的背景图索引列表

        Returns:
            tuple: (status, total_count, []) 立即返回，前端轮询获取进度
        """
        from app.repositories.smart_slice_repository import SmartSliceRepository
        from app.core.exceptions import ValidationError

        logger.info(f"[DEBUG 1] Task {task_id} generate_images called, user_id={user_id}, indices={selected_background_indices}")

        repo = SmartSliceRepository(self.db)
        task = repo.get_by_id_and_user(task_id, user_id)
        logger.info(f"[DEBUG 2] Task {task_id} loaded, status={task.status}, recognized_data={task.recognized_data[:200] if task.recognized_data else 'None'}...")

        # 验证状态必须是 pending_select
        if task.status != SmartSliceTaskStatus.PENDING_SELECT.value:
            logger.error(f"[DEBUG 3] Task {task_id} status check failed: expected PENDING_SELECT, got {task.status}")
            raise ValidationError(f"当前状态不允许生成图片，状态: {task.status}")

        # 幂等检查：如果是 generating 状态，拒绝重复请求
        if task.status == SmartSliceTaskStatus.GENERATING.value:
            raise ValidationError("任务正在生成中，请勿重复提交")

        # 获取背景图列表（从 recognized_data 中获取）
        recognized_data = task.get_recognized_data()
        logger.info(f"[DEBUG 4] Task {task_id} recognized_data keys={list(recognized_data.keys()) if recognized_data else 'None'}")

        background_urls = recognized_data.get("background_urls", [])
        logger.info(f"[DEBUG 5] Task {task_id} background_urls count={len(background_urls)}, first 3={background_urls[:3] if background_urls else []}")

        # 转换缩略图 URL 为原图 URL（兼容旧数据）
        # /bgpic/thumb_pic/thumb_XXX.png -> /bgpic/images/pic/XXX.png
        from app.services.smart_slice.background_matching_service import BackgroundMatchingService
        bg_matching_service = BackgroundMatchingService(self.db)
        original_background_urls = bg_matching_service.convert_thumb_url_to_original(background_urls)
        logger.info(f"[DEBUG 6] Task {task_id} converted URLs count={len(original_background_urls)}, first 3={original_background_urls[:3] if original_background_urls else []}")

        logger.info(f"Task {task_id} generate_images: background_urls={background_urls}, converted={original_background_urls}")

        if not original_background_urls:
            logger.error(f"Task {task_id} 没有可用的背景图 after conversion")
            raise ValidationError("没有可用的背景图，请先进行背景匹配")

        # 如果有转换，更新 recognized_data 以保持一致性
        if original_background_urls != background_urls:
            recognized_data["background_urls"] = original_background_urls
            task.set_recognized_data(recognized_data)
            self.db.flush()

        # 使用转换后的 URL
        background_urls = original_background_urls

        # 验证索引
        valid_indices = []
        for idx in selected_background_indices:
            if 0 <= idx < len(background_urls):
                valid_indices.append(idx)
            else:
                raise ValidationError(f"无效的背景图索引: {idx}")

        if not valid_indices:
            raise ValidationError("请至少选择一张背景图")

        # 获取选中的背景图 URL
        selected_bg_urls = [background_urls[i] for i in valid_indices]

        # 初始化生成进度和图片状态
        total = len(selected_bg_urls)
        task.set_generation_progress(0, total)
        task.init_generated_images_detail(total)
        task.set_selected_backgrounds(selected_bg_urls)
        task.status = SmartSliceTaskStatus.GENERATING.value
        self.db.flush()

        # 通过 task_queue_service.enqueue_task 加入队列
        from app.services.task_queue_service import task_queue_service, TaskType
        logger.info(f"Task {task_id} 正在加入生成队列...")
        await task_queue_service.enqueue_task(task_id, TaskType.GENERATE)
        logger.info(f"Task {task_id} 已加入生成队列")

        # 立即返回，不等待生成完成
        return ("generating", total, [])

    async def process_generate_task(
        self,
        task_id: str,
        user_id: int,
        selected_background_urls: list[str],
        dish_name: str,
    ) -> None:
        """
        处理图片生成任务（由任务队列调用）

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            selected_background_urls: 选中的背景图 URL 列表
            dish_name: 菜名
        """
        import asyncio
        from app.core.database import SessionLocal
        from app.services.vision.image_generation_service import ImageGenerationService

        logger.info(f"[生成器] process_generate_task 被调用, task_id={task_id}, user_id={user_id}, backgrounds数量={len(selected_background_urls)}")

        # 创建新的数据库 session 确保线程/协程安全
        db = SessionLocal()
        try:
            # 重新从数据库加载任务
            task = db.query(SmartSliceTask).filter(
                SmartSliceTask.id == task_id
            ).first()

            if not task:
                logger.warning(f"[生成器] Task {task_id} not found in database")
                return

            # 安全检查：如果任务状态不是 GENERATING，说明已经被处理过或有其他问题，跳过
            if task.status != SmartSliceTaskStatus.GENERATING.value:
                logger.warning(f"[生成器] Task {task_id} status is {task.status}, expected GENERATING. Skipping.")
                return

            logger.info(f"[生成器] Task {task_id} 开始处理, dish_name={dish_name}")

            # 更新总进度
            total = len(selected_background_urls)
            task.set_generation_progress(0, total)
            task.status = SmartSliceTaskStatus.GENERATING.value
            db.commit()

            # 获取原始菜品图片URL（第一参考图）
            original_image_url = task.image_url

            # 从配置读取生成提示词
            from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
            ms = SmartSliceWorkflowService(db)
            config = await ms.get_smart_slice_config()
            # 优先使用配置的生成提示词模板，如果没有则使用默认值
            generate_prompt_template = getattr(config, 'generate_prompt', None) or "专业美食摄影，{dish_name}，暖色调，精美摆盘，高清细节"
            prompt = generate_prompt_template.format(dish_name=dish_name)

            # 使用 ImageGenerationService 生成图片
            image_gen_service = ImageGenerationService()

            # 并发生成
            tasks = [
                self._generate_single_image(
                    image_gen_service=image_gen_service,
                    task_id=task_id,
                    user_id=user_id,
                    index=i,
                    dish_url=original_image_url,  # 第一参考图：原始菜品图
                    bg_url=bg_url,               # 第二参考图：背景图
                    prompt=prompt
                )
                for i, bg_url in enumerate(selected_background_urls)
            ]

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
                task.status = SmartSliceTaskStatus.PENDING_CONSUME.value
                logger.info(f"Task {task_id} partially succeeded: {success_count}/{total} images")
            else:
                task.status = SmartSliceTaskStatus.FAILED.value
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
        image_gen_service,
        task_id: str,
        user_id: int,
        index: int,
        dish_url: str,
        bg_url: str,
        prompt: str,
    ) -> dict:
        """生成单张图片

        Args:
            image_gen_service: 图片生成服务实例
            task_id: 任务ID
            user_id: 用户ID
            index: 图片索引
            dish_url: 原始菜品图URL（第一参考图）
            bg_url: 背景图URL（第二参考图）
            prompt: 生成提示词
        """
        try:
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