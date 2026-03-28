"""智能成片插件实现"""
import logging
from typing import Any

from fastapi import FastAPI

from app.core.plugin.base import Plugin

logger = logging.getLogger(__name__)


class SmartSlicePlugin(Plugin):
    """智能成片插件

    将普通菜品照片转换为专业级营销素材
    """

    def __init__(self):
        super().__init__()
        self._app: FastAPI | None = None

    @property
    def id(self) -> str:
        """插件唯一标识符"""
        return "smart_slice"

    @property
    def name(self) -> str:
        """插件显示名称"""
        return "智能成片"

    @property
    def description(self) -> str:
        """插件描述"""
        return "将普通菜品照片转换为专业级营销素材"

    @property
    def version(self) -> str:
        """插件版本"""
        return "1.0.0"

    def register(self, app: FastAPI) -> None:
        """注册插件到应用"""
        self._app = app

        # 注册 API 路由
        from .api import router
        app.include_router(router)

        logger.info(f"Plugin '{self.name}' registered successfully")

    def unregister(self) -> None:
        """取消注册插件，清理资源"""
        self._app = None
        logger.info(f"Plugin '{self.name}' unregistered")

    def get_steps(self) -> list[str]:
        """获取插件步骤列表"""
        from . import STEPS
        return STEPS

    def get_step_requires_confirm(self) -> list[str]:
        """获取需要用户确认的步骤"""
        from . import STEP_REQUIRES_CONFIRM
        return STEP_REQUIRES_CONFIRM

    def is_step_auto(self, step: str) -> bool:
        """判断步骤是否自动执行（不需要确认）"""
        return step not in self.get_step_requires_confirm()
