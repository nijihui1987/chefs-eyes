"""智能成片插件

将普通菜品照片转换为专业级营销素材
"""

from .plugin import SmartSlicePlugin

# 插件元数据
PLUGIN_ID = "smart_slice"
PLUGIN_NAME = "智能成片"
PLUGIN_DESCRIPTION = "将普通菜品照片转换为专业级营销素材"

# 步骤定义
STEPS = ["recognizing", "matching", "generating"]

# 需要用户确认的步骤
STEP_REQUIRES_CONFIRM = ["matching"]

__all__ = [
    "SmartSlicePlugin",
    "PLUGIN_ID",
    "PLUGIN_NAME",
    "PLUGIN_DESCRIPTION",
    "STEPS",
    "STEP_REQUIRES_CONFIRM",
]