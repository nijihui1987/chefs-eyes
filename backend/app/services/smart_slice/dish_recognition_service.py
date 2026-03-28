"""菜品识别服务

负责调用 DashScope VL 模型进行菜品识别
"""

import json
import logging
import re
from typing import Optional

from sqlalchemy.orm import Session

from app.schemas.smart_slice import DishRecognizeResponse, SmartSliceConfigResponse
from app.services.vision.image_understanding_service import ImageUnderstandingService

logger = logging.getLogger(__name__)


class DishRecognitionService:
    """菜品识别服务"""

    def __init__(self, db: Session):
        self.db = db
        self._image_understanding_service = ImageUnderstandingService()

    async def recognize_dish(
        self,
        image_url: str,
        user_id: Optional[int] = None,
    ) -> DishRecognizeResponse:
        """
        菜品识别（第一步）

        Args:
            image_url: 菜品图片 URL
            user_id: 用户 ID（可选，如果提供则自动创建任务）

        Returns:
            DishRecognizeResponse: 识别结果（成功时包含 task_id）
        """
        # 获取配置
        config = await self._get_smart_slice_config()

        # 构建提示词
        system_prompt = config.system_prompt
        user_template = config.user_template
        suffix = config.suffix

        # 调用视觉理解 API
        question = f"{user_template}\n\n{suffix}"

        try:
            result = await self._image_understanding_service.understand_image(
                image_url=image_url,
                question=question,
                model="qwen-vl-plus",
            )
        except Exception as e:
            error_msg = str(e)
            error_msg_lower = error_msg.lower()
            # 根据错误信息返回对应的 error_code
            if "违规" in error_msg or "forbidden" in error_msg_lower or "violation" in error_msg_lower or "data_inspection_failed" in error_msg_lower or "inappropriate" in error_msg_lower:
                return DishRecognizeResponse(
                    status="error",
                    error_code="VIOLATION_IMAGE",
                    error_message="图片内容违规，请更换图片后重试",
                )
            elif "non_dish" in error_msg_lower or "非菜品" in error_msg:
                return DishRecognizeResponse(
                    status="error",
                    error_code="NON_DISH_IMAGE",
                    error_message="未检测到菜品主体，请上传菜品图片",
                )
            elif "multiple" in error_msg_lower or "多菜品" in error_msg:
                return DishRecognizeResponse(
                    status="error",
                    error_code="MULTIPLE_DISHES",
                    error_message="检测到多个菜品，请上传单一菜品的图片",
                )
            elif "media format" in error_msg_lower or "data inspection" in error_msg_lower or "unsupportedmediatype" in error_msg_lower or "不支持的媒体格式" in error_msg:
                return DishRecognizeResponse(
                    status="error",
                    error_code="UNSUPPORTED_IMAGE_FORMAT",
                    error_message="图片格式不支持，请上传 jpg、png 等常见格式的图片",
                )
            else:
                return DishRecognizeResponse(
                    status="error",
                    error_code="UNKNOWN_ERROR",
                    error_message=f"菜品识别失败: {error_msg}",
                )

        # 解析 LLM 返回的 JSON
        answer = result.answer
        recognized_data = self._parse_dish_json(answer)

        # 检查是否解析成功
        if not recognized_data or not recognized_data.get("dish_name"):
            # 检查答案中是否包含错误指示
            answer_lower = answer.lower()
            if "违规" in answer or "forbidden" in answer_lower or "violation" in answer_lower or "data_inspection_failed" in answer_lower or "inappropriate" in answer_lower:
                return DishRecognizeResponse(
                    status="error",
                    error_code="VIOLATION_IMAGE",
                    error_message="图片内容违规，请更换图片后重试",
                )
            elif "非菜品" in answer or "non-dish" in answer_lower:
                return DishRecognizeResponse(
                    status="error",
                    error_code="NON_DISH_IMAGE",
                    error_message="未检测到菜品主体，请上传菜品图片",
                )
            elif "多菜品" in answer or "multiple" in answer_lower:
                return DishRecognizeResponse(
                    status="error",
                    error_code="MULTIPLE_DISHES",
                    error_message="检测到多个菜品，请上传单一菜品的图片",
                )
            else:
                return DishRecognizeResponse(
                    status="error",
                    error_code="PARSE_ERROR",
                    error_message="无法识别菜品，请上传清晰的菜品图片",
                )

        # 生成 search_text
        search_text = self._generate_search_text(
            dish_name=recognized_data.get("dish_name", ""),
            business_type=recognized_data.get("business_type", ""),
            cuisine_type=recognized_data.get("cuisine_type", ""),
            main_ingredients=recognized_data.get("main_ingredients", []),
            description=recognized_data.get("description", ""),
        )

        # 如果提供了 user_id，自动创建任务
        task_id = None
        if user_id is not None:
            try:
                from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
                workflow_service = SmartSliceWorkflowService(self.db)
                # 创建任务
                task_create_data = {
                    "image_url": image_url,
                    "dish_name": recognized_data.get("dish_name", ""),
                    "recognized_items": recognized_data.get("main_ingredients", []),
                }
                from app.schemas.smart_slice import SmartSliceTaskCreate
                task_create = SmartSliceTaskCreate(**task_create_data)
                task, _ = await workflow_service.create_task(user_id, task_create)
                task_id = task.id
            except Exception as e:
                logger.warning(f"自动创建任务失败: {e}")

        return DishRecognizeResponse(
            status="success",
            task_id=task_id,
            dish_name=recognized_data.get("dish_name", ""),
            business_type=recognized_data.get("business_type", ""),
            cuisine_type=recognized_data.get("cuisine_type", ""),
            main_ingredients=recognized_data.get("main_ingredients", []),
            cooking_method=recognized_data.get("cooking_method", ""),
            description=recognized_data.get("description", ""),
            photo_tips=recognized_data.get("photo_tips", ""),
            search_text=search_text,
        )

    def _parse_dish_json(self, text: str) -> dict:
        """解析 LLM 返回的文本，提取 JSON"""
        try:
            # 尝试直接解析
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试提取 ```json ... ``` 块
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # 尝试提取 { ... } 部分
        brace_start = text.find('{')
        brace_end = text.rfind('}')
        if brace_start != -1 and brace_end != -1 and brace_end > brace_start:
            try:
                return json.loads(text[brace_start:brace_end + 1])
            except json.JSONDecodeError:
                pass

        # 返回默认空结构
        return {
            "dish_name": "",
            "business_type": "",
            "cuisine_type": "",
            "main_ingredients": [],
            "cooking_method": "",
            "description": "",
            "photo_tips": "",
        }

    def _generate_search_text(
        self,
        dish_name: str,
        business_type: str,
        cuisine_type: str,
        main_ingredients: list,
        description: str,
    ) -> str:
        """生成用于向量检索的文本"""
        parts = [dish_name, business_type, cuisine_type]
        if main_ingredients:
            parts.append(",".join(main_ingredients[:5]))
        if description:
            # 取描述的前50个字
            parts.append(description[:50])
        return " ".join(filter(None, parts))

    async def _get_smart_slice_config(self) -> SmartSliceConfigResponse:
        """获取智能成片功能配置"""
        from app.services.smart_slice.workflow_service import SmartSliceWorkflowService
        workflow_service = SmartSliceWorkflowService(self.db)
        return await workflow_service.get_smart_slice_config()