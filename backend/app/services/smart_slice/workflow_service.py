"""智能成片主编排服务

整合菜品识别、背景匹配、图片生成、消费扣费等服务
"""

import json
import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError, NotFoundError
from app.models.smart_slice import SmartSliceTask, SmartSliceTaskStatus
from app.repositories.smart_slice_repository import SmartSliceRepository
from app.schemas.smart_slice import (
    SmartSliceTaskCreate,
    SmartSliceTaskUpdate,
    SmartSliceTaskSelect,
    BackgroundMatchRequest,
    BackgroundMatchResponse,
    SmartSliceConfigResponse,
    SmartSliceConfigUpdate,
)

logger = logging.getLogger(__name__)


class SmartSliceWorkflowService:
    """智能成片主编排服务"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = SmartSliceRepository(db)

    async def create_task(self, user_id: int, request: SmartSliceTaskCreate) -> tuple[SmartSliceTask, list]:
        """
        创建智能成片任务

        Args:
            user_id: 用户 ID
            request: 创建任务请求

        Returns:
            tuple: (创建的任务, 背景图列表)
        """
        # 创建任务
        task = self.repo.create(
            user_id=user_id,
            image_url=request.image_url,
            dish_name=request.dish_name,
            recognized_items=request.recognized_items,
        )

        # 自动执行向量检索获取背景图
        try:
            # 获取配置中的 background_count_x
            config = await self.get_smart_slice_config()
            limit = config.background_count_x

            # 执行向量检索
            from app.services.smart_slice.background_matching_service import BackgroundMatchingService
            bg_matching_service = BackgroundMatchingService(self.db)
            match_request = BackgroundMatchRequest(
                dish_name=request.dish_name,
                recognized_items=request.recognized_items or [],
                limit=limit,
            )
            match_result = await bg_matching_service.match_background(match_request)
            backgrounds = match_result.backgrounds

            # 将背景图 URL 保存到 recognized_data 中
            recognized_data = {
                "background_urls": [bg.url for bg in backgrounds],
                "background_scores": [bg.score for bg in backgrounds],
            }
            task.set_recognized_data(recognized_data)

            # 根据检索结果设置状态
            if backgrounds:
                # 有背景图，设置为待选择
                task = self.repo.update_status(
                    task_id=task.id,
                    status=SmartSliceTaskStatus.PENDING_SELECT.value,
                )
            else:
                # 没有找到匹配的背景图
                task = self.repo.update_status(
                    task_id=task.id,
                    status=SmartSliceTaskStatus.FAILED.value,
                    error_message="未找到匹配的背景图，请稍后重试",
                )

        except Exception as e:
            # 向量检索异常
            logger.error(f"向量检索异常 for task {task.id}: {e}")
            task = self.repo.update_status(
                task_id=task.id,
                status=SmartSliceTaskStatus.FAILED.value,
                error_message=f"向量检索失败: {str(e)}",
            )
            backgrounds = []

        return task, backgrounds

    async def get_task(self, task_id: str, user_id: int) -> SmartSliceTask:
        """
        获取任务详情

        Args:
            task_id: 任务 ID
            user_id: 用户 ID

        Returns:
            SmartSliceTask: 任务对象
        """
        return self.repo.get_by_id_and_user(task_id, user_id)

    async def get_task_for_polling(self, task_id: str) -> SmartSliceTask:
        """
        获取任务详情（轮询用，不校验用户）

        Args:
            task_id: 任务 ID

        Returns:
            SmartSliceTask: 任务对象
        """
        return self.repo.get_by_id_for_polling(task_id)

    async def update_task(
        self,
        task_id: str,
        user_id: int,
        request: "SmartSliceTaskUpdate",
    ) -> tuple[SmartSliceTask, list]:
        """
        更新任务信息并重新执行向量检索

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            request: 更新请求

        Returns:
            tuple: (更新后的任务, 新的背景图列表)
        """
        task = self.repo.get_by_id_and_user(task_id, user_id)

        # 验证状态（只有 pending 或 pending_select 可以更新）
        if task.status not in [
            SmartSliceTaskStatus.PENDING.value,
            SmartSliceTaskStatus.PENDING_SELECT.value,
        ]:
            raise ValidationError(f"当前任务状态不允许更新，状态: {task.status}")

        # 更新任务信息
        task.dish_name = request.dish_name
        task.set_recognized_items(request.recognized_items)

        # 保存识别数据（包含 dish_name 和 recognized_items）
        recognized_data = task.get_recognized_data()
        recognized_data["dish_name"] = request.dish_name
        recognized_data["recognized_items"] = request.recognized_items
        task.set_recognized_data(recognized_data)

        self.db.flush()

        # 重新执行向量检索
        try:
            config = await self.get_smart_slice_config()
            limit = config.background_count_x

            from app.services.smart_slice.background_matching_service import BackgroundMatchingService
            bg_matching_service = BackgroundMatchingService(self.db)
            match_request = BackgroundMatchRequest(
                dish_name=request.dish_name,
                recognized_items=request.recognized_items or [],
                limit=limit,
            )
            match_result = await bg_matching_service.match_background(match_request)
            backgrounds = match_result.backgrounds

            # 更新背景图信息（合并到现有 recognized_data）
            recognized_data = task.get_recognized_data()
            recognized_data["background_urls"] = [bg.url for bg in backgrounds]
            recognized_data["background_scores"] = [bg.score for bg in backgrounds]
            task.set_recognized_data(recognized_data)

            # 根据检索结果设置状态
            if backgrounds:
                # 有背景图，设置为待选择
                task.status = SmartSliceTaskStatus.PENDING_SELECT.value
            else:
                # 没有找到匹配的背景图
                task.status = SmartSliceTaskStatus.FAILED.value
                task.error_message = "未找到匹配的背景图，请稍后重试"

        except Exception as e:
            logger.error(f"向量检索异常 for task {task.id}: {e}")
            task.status = SmartSliceTaskStatus.FAILED.value
            task.error_message = f"向量检索失败: {str(e)}"
            backgrounds = []

        self.db.flush()
        return task, backgrounds

    async def get_tasks(
        self,
        user_id: int,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[SmartSliceTask], int]:
        """
        获取用户任务列表

        Args:
            user_id: 用户 ID
            status: 状态过滤
            page: 页码
            page_size: 每页数量

        Returns:
            tuple: (任务列表, 总数)
        """
        skip = (page - 1) * page_size
        return self.repo.get_list_by_user(
            user_id=user_id,
            status=status,
            skip=skip,
            limit=page_size,
        )

    async def select_images(
        self,
        task_id: str,
        user_id: int,
        request: SmartSliceTaskSelect,
    ) -> SmartSliceTask:
        """
        提交图片选择

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            request: 选择请求

        Returns:
            SmartSliceTask: 更新后的任务
        """
        task = self.repo.get_by_id_and_user(task_id, user_id)

        # 验证状态
        if task.status != SmartSliceTaskStatus.PENDING_SELECT.value:
            raise ValidationError(f"当前任务状态不允许选择图片，状态: {task.status}")

        # 获取生成的图片
        generated_images = task.get_generated_images()

        # 验证索引
        for idx in request.selected_indices:
            if idx < 0 or idx >= len(generated_images):
                raise ValidationError(f"无效的图片索引: {idx}")

        # 设置选中的图片
        selected_images = [generated_images[i] for i in request.selected_indices]
        task.set_selected_images(selected_images)

        # 更新状态为 enhancing
        task = self.repo.update_status(
            task_id=task_id,
            status=SmartSliceTaskStatus.ENHANCING.value,
        )

        # TODO: 触发高清处理流程

        return task

    async def confirm_step(
        self,
        task_id: str,
        user_id: int,
        selected_background_id: str,
        selected_background_index: int,
    ) -> tuple[SmartSliceTask, str]:
        """
        处理用户确认步骤（matching → generating）

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
            selected_background_id: 选中的背景图 ID
            selected_background_index: 选中的背景图索引

        Returns:
            tuple: (更新后的任务, 选中的背景图 URL)
        """
        from app.schemas.smart_slice import ConfirmStepRequest
        from app.services.smart_slice.image_generation_service import SmartSliceImageGenerationService

        task = self.repo.get_by_id_and_user(task_id, user_id)

        # 验证状态必须是 pending_select
        if task.status != SmartSliceTaskStatus.PENDING_SELECT.value:
            raise ValidationError(f"当前任务状态不允许确认，状态: {task.status}")

        # 获取背景图列表
        recognized_data = task.get_recognized_data()
        background_urls = recognized_data.get("background_urls", [])

        if not background_urls:
            raise ValidationError("没有可用的背景图，请先进行背景匹配")

        # 验证索引
        if selected_background_index < 0 or selected_background_index >= len(background_urls):
            raise ValidationError(f"无效的背景图索引: {selected_background_index}")

        # 获取选中的背景图 URL
        selected_background_url = background_urls[selected_background_index]

        # 保存用户选择到 recognized_data
        recognized_data["selected_background_id"] = selected_background_id
        recognized_data["selected_background_index"] = selected_background_index
        recognized_data["selected_background_url"] = selected_background_url
        task.set_recognized_data(recognized_data)

        # 设置选中的背景图（单个）
        task.set_selected_backgrounds([selected_background_url])

        # 初始化生成进度
        task.set_generation_progress(0, 1)
        task.init_generated_images_detail(1)

        # 更新状态为 generating
        task = self.repo.update_status(
            task_id=task_id,
            status=SmartSliceTaskStatus.GENERATING.value,
        )

        # 触发异步生成（不等待完成）
        image_gen_service = SmartSliceImageGenerationService(self.db)
        # 使用单个背景图生成
        await image_gen_service.generate_images(
            task_id=task_id,
            user_id=user_id,
            selected_background_indices=[selected_background_index],
        )

        return task, selected_background_url

    async def cancel_task(self, task_id: str, user_id: int) -> None:
        """
        删除任务（软删除）

        Args:
            task_id: 任务 ID
            user_id: 用户 ID
        """
        # 软删除任务（会验证任务所属）
        self.repo.delete(task_id, user_id)

    async def restore_task(self, task_id: str) -> None:
        """
        恢复任务（Admin）

        Args:
            task_id: 任务 ID
        """
        # 恢复已删除的任务（Admin 可以恢复任何任务）
        self.repo.restore(task_id)

    async def match_background(self, request: BackgroundMatchRequest) -> BackgroundMatchResponse:
        """
        背景图匹配

        Args:
            request: 匹配请求

        Returns:
            BackgroundMatchResponse: 匹配结果
        """
        from app.services.smart_slice.background_matching_service import BackgroundMatchingService
        bg_matching_service = BackgroundMatchingService(self.db)
        return await bg_matching_service.match_background(request)

    async def update_task_status(
        self,
        task_id: str,
        status: str,
        error_message: str | None = None,
    ) -> SmartSliceTask:
        """
        更新任务状态（供内部或任务队列调用）

        Args:
            task_id: 任务 ID
            status: 新状态
            error_message: 错误信息

        Returns:
            SmartSliceTask: 更新后的任务
        """
        return self.repo.update_status(
            task_id=task_id,
            status=status,
            error_message=error_message,
        )

    async def set_generated_images(self, task_id: str, images: list[str]) -> SmartSliceTask:
        """
        设置生成的图片

        Args:
            task_id: 任务 ID
            images: 图片 URL 列表

        Returns:
            SmartSliceTask: 更新后的任务
        """
        return self.repo.set_generated_images(task_id, images)

    # ============== 配置管理 ==============

    MASTERPIECE_CONFIG_GROUP = "smart_slice"

    # 默认配置
    DEFAULT_CONFIG = {
        "subtitle": "",
        "system_prompt": "你是一个专业的菜品识别专家。请分析用户上传的菜品图片，返回详细的菜品信息。",
        "user_template": """请分析这张菜品图片，返回以下信息的 JSON 格式：
{
  "dish_name": "菜品名称",
  "business_type": "所属业态（中式餐饮、西餐、日韩料理、烧烤、烤肉等）",
  "cuisine_type": "所属菜系（川菜、粤菜、湘菜、鲁菜等）",
  "main_ingredients": ["原料1", "原料2", "原料3"],
  "cooking_method": "主要做法",
  "description": "整体详细描述",
  "photo_tips": "摄影建议"
}""",
        "suffix": "请严格以 JSON 格式返回，不要包含其他文字。",
        "editable_fields": '["dish_name", "business_type", "cuisine_type"]',
        "visible_fields": '["dish_name", "business_type", "cuisine_type", "main_ingredients", "cooking_method", "description", "photo_tips"]',
        "background_count_x": "10",
        "select_count_max": "6",
        "show_background_name": "true",
        "watermark_text": "AI菜品图",
        "watermark_position": "bottom-right",
        "watermark_opacity": "30",
        "coin_cost_per_image": "5",
        "max_select_output": "3",
        "hd_enhance_coin": "5",
    }

    async def get_smart_slice_config(self) -> SmartSliceConfigResponse:
        """获取智能成片功能配置"""
        from app.services.config_service import ConfigService

        config_service = ConfigService(self.db)

        # 获取所有配置
        configs = config_service.get_group_configs(self.MASTERPIECE_CONFIG_GROUP, decrypt=False)

        # 转换为字典
        config_dict = {c["config_key"]: c["config_value"] for c in configs}

        # 填充默认值
        for key, default_value in self.DEFAULT_CONFIG.items():
            if key not in config_dict or not config_dict[key]:
                config_dict[key] = default_value

        # 解析 JSON 字段
        try:
            editable_fields = json.loads(config_dict.get("editable_fields", "[]"))
        except json.JSONDecodeError:
            editable_fields = ["dish_name", "business_type", "cuisine_type"]

        try:
            visible_fields = json.loads(config_dict.get("visible_fields", "[]"))
        except json.JSONDecodeError:
            visible_fields = ["dish_name", "business_type", "cuisine_type", "main_ingredients", "cooking_method", "description", "photo_tips"]

        return SmartSliceConfigResponse(
            subtitle=config_dict.get("subtitle", ""),
            system_prompt=config_dict.get("system_prompt", ""),
            user_template=config_dict.get("user_template", ""),
            suffix=config_dict.get("suffix", ""),
            editable_fields=editable_fields,
            visible_fields=visible_fields,
            background_count_x=int(config_dict.get("background_count_x", "10")),
            select_count_max=int(config_dict.get("select_count_max", "6")),
            show_background_name=config_dict.get("show_background_name", "true").lower() == "true",
            generate_prompt=config_dict.get("generate_prompt", "专业美食摄影，{dish_name}，暖色调，精美摆盘，高清细节"),
            watermark_text=config_dict.get("watermark_text", ""),
            watermark_position=config_dict.get("watermark_position", "bottom-right"),
            watermark_opacity=int(config_dict.get("watermark_opacity", "30")),
            watermark_enabled=config_dict.get("watermark_enabled", "true").lower() == "true",
            coin_cost_per_image=int(config_dict.get("coin_cost_per_image", "5")),
            max_select_output=int(config_dict.get("max_select_output", "3")),
            hd_enhance_coin=int(config_dict.get("hd_enhance_coin", "5")),
        )

    async def update_smart_slice_config(
        self,
        request: SmartSliceConfigUpdate,
    ) -> SmartSliceConfigResponse:
        """更新智能成片功能配置"""
        from app.services.config_service import ConfigService

        config_service = ConfigService(self.db)

        # 获取当前配置
        current = await self.get_smart_slice_config()
        update_data = request.model_dump(exclude_unset=True)

        # 定义配置映射
        config_mappings = {
            "subtitle": ("subtitle", False),
            "system_prompt": ("system_prompt", False),
            "user_template": ("user_template", False),
            "suffix": ("suffix", False),
            "editable_fields": ("editable_fields", False),
            "visible_fields": ("visible_fields", False),
            "background_count_x": ("background_count_x", False),
            "select_count_max": ("select_count_max", False),
            "show_background_name": ("show_background_name", False),
            "generate_prompt": ("generate_prompt", False),
            "watermark_text": ("watermark_text", False),
            "watermark_position": ("watermark_position", False),
            "watermark_opacity": ("watermark_opacity", False),
            "watermark_enabled": ("watermark_enabled", False),
            "coin_cost_per_image": ("coin_cost_per_image", False),
            "max_select_output": ("max_select_output", False),
            "hd_enhance_coin": ("hd_enhance_coin", False),
        }

        # 更新每个配置项
        for field_name, value in update_data.items():
            if field_name in config_mappings:
                config_key, is_encrypted = config_mappings[field_name]
                # 转换值为字符串
                if value is None:
                    str_value = ""
                elif isinstance(value, bool):
                    str_value = "true" if value else "false"
                elif isinstance(value, list):
                    str_value = json.dumps(value, ensure_ascii=False)
                else:
                    str_value = str(value)

                # 获取或创建配置
                existing = config_service.get_config(self.MASTERPIECE_CONFIG_GROUP, config_key, decrypt=False)
                if existing:
                    config_service.update_config(
                        config_id=existing["id"],
                        config_value=str_value,
                        is_encrypted=is_encrypted,
                    )
                else:
                    config_service.create_config(
                        group_key=self.MASTERPIECE_CONFIG_GROUP,
                        config_key=config_key,
                        config_value=str_value,
                        description=f"智能成片配置项: {config_key}",
                        is_encrypted=is_encrypted,
                    )

        return await self.get_smart_slice_config()

    # ============== 任务审核 ==============

    async def get_pending_audit_tasks(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[SmartSliceTask], int]:
        """
        获取待审核任务列表（Admin）

        Args:
            page: 页码
            page_size: 每页数量

        Returns:
            tuple: (任务列表, 总数)
        """
        return self.repo.get_pending_audit_tasks(page=page, page_size=page_size)

    async def audit_task(
        self,
        task_id: str,
        action: str,
        reason: str | None = None,
    ) -> SmartSliceTask:
        """
        审核任务（Admin）

        Args:
            task_id: 任务 ID
            action: 审核动作 (approve/reject)
            reason: 拒绝原因

        Returns:
            SmartSliceTask: 更新后的任务
        """
        if action == "approve":
            return self.repo.approve_task(task_id)
        elif action == "reject":
            if not reason:
                raise ValidationError("拒绝审核时必须提供原因")
            return self.repo.reject_task(task_id, reason)
        else:
            raise ValidationError(f"无效的审核动作: {action}，必须是 approve 或 reject")