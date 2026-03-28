"""大师成相 Schema 别名（兼容层）

此文件保留用于向后兼容，新的实现位于 schemas/smart_slice.py
所有类型都从 smart_slice.py 导入并起别名
"""
from app.schemas.smart_slice import (
    # 背景匹配
    BackgroundMatchRequest,
    BackgroundMatchResponse,
    # 任务相关
    SmartSliceTaskResponse as MasterpieceTaskResponse,
    SmartSliceTaskListResponse as MasterpieceTaskListResponse,
    SmartSliceTaskCreateResponse as MasterpieceTaskCreateResponse,
    SmartSliceSelectResponse as MasterpieceSelectResponse,
    # 通用
    MessageResponse,
    # 识别相关
    DishRecognizeRequest,
    DishRecognizeResponse,
    # 配置相关
    SmartSliceConfigResponse as MasterpieceConfigResponse,
    SmartSliceConfigUpdate as MasterpieceConfigUpdate,
    # 消费相关
    SmartSliceConsumeRequest as MasterpieceConsumeRequest,
    SmartSliceConsumeResponse as MasterpieceConsumeResponse,
    # 生成相关
    TaskGenerateRequest,
    TaskGenerateResponse,
    # 背景图相关
    BackgroundImageListResponse,
    BackgroundImageUploadResponse,
    BackgroundImageItem,
    # 步骤确认
    ConfirmStepRequest,
    ConfirmStepResponse,
    # 审核相关
    AuditTaskRequest,
    AuditTaskResponse,
    PendingAuditTaskResponse,
)

# 任务相关类型别名
SmartSliceTaskCreate = DishRecognizeRequest  # 复用识别请求作为创建请求
SmartSliceTaskUpdate = DishRecognizeRequest  # 复用识别请求作为更新请求
SmartSliceTaskSelect = BackgroundMatchRequest  # 复用背景匹配请求作为选择请求

# 导出 Masterpiece* 别名供 api/v1/business/masterpiece.py 使用
MasterpieceTaskCreate = DishRecognizeRequest
MasterpieceTaskUpdate = DishRecognizeRequest
MasterpieceTaskSelect = BackgroundMatchRequest
