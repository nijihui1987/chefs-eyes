"""智能成片 Schema"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ============== 生成进度 ==============

class GenerationImageItem(BaseModel):
    """生成图片项"""

    index: int = Field(..., description="图片索引")
    url: Optional[str] = Field(None, description="图片 URL")
    status: str = Field(..., description="状态: pending, success, failed")
    error: Optional[str] = Field(None, description="错误信息")


class GenerationProgress(BaseModel):
    """生成进度"""

    current: int = Field(default=0, description="当前完成数量")
    total: int = Field(default=0, description="总数量")
    message: str = Field(default="", description="进度消息")


class EnhanceProgress(BaseModel):
    """高清处理进度"""

    current: int = Field(default=0, description="当前完成数量")
    total: int = Field(default=0, description="总数量")
    message: str = Field(default="", description="进度消息")


class SmartSliceTaskCreate(BaseModel):
    """创建智能成片任务"""

    image_url: str = Field(..., description="原始菜品图片 URL")
    dish_name: str = Field(..., max_length=100, description="菜名")
    recognized_items: list[str] = Field(default=[], description="已识别出的食材列表")


class SmartSliceTaskSelect(BaseModel):
    """提交图片选择"""

    selected_indices: list[int] = Field(..., min_length=1, description="选择的图片索引列表")


class BackgroundMatchRequest(BaseModel):
    """背景图匹配请求"""

    dish_name: str = Field(..., max_length=100, description="菜名")
    recognized_items: list[str] = Field(default=[], description="识别出的食材")
    limit: int = Field(default=3, ge=1, le=10, description="返回数量")


class BackgroundMatchItem(BaseModel):
    """背景图匹配项"""

    url: str = Field(..., description="背景图 URL")
    score: float = Field(..., description="相似度分数")


class BackgroundMatchResponse(BaseModel):
    """背景图匹配响应"""

    backgrounds: list[BackgroundMatchItem] = Field(..., description="匹配的背景图列表")


class SmartSliceTaskResponse(BaseModel):
    """智能成片任务响应"""

    id: str
    image_url: str
    dish_name: str
    status: str
    recognized_items: list[str]
    generated_images: list[str] = Field(default=[], description="简单图片 URL 列表（兼容）")
    generated_images_detail: list[GenerationImageItem] = Field(default=[], description="生成图片详细状态")
    selected_images: list[str]
    hd_images: list[str]
    backgrounds: list[BackgroundMatchItem] = Field(default=[], description="匹配的背景图列表")
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    # 新增字段
    generation_progress: Optional[GenerationProgress] = Field(None, description="生成进度")
    success_count: Optional[int] = Field(None, description="成功图片数量")
    failed_count: Optional[int] = Field(None, description="失败图片数量")

    model_config = {"from_attributes": True}


class SmartSliceTaskListResponse(BaseModel):
    """智能成片任务列表响应"""

    tasks: list[SmartSliceTaskResponse]
    total: int
    page: int
    page_size: int


class SmartSliceTaskCreateResponse(BaseModel):
    """创建任务响应"""

    task_id: str
    status: str
    created_at: datetime
    backgrounds: list[BackgroundMatchItem] = Field(default=[], description="匹配的背景图列表")


class SmartSliceSelectResponse(BaseModel):
    """选择图片响应"""

    task_id: str
    status: str


class MessageResponse(BaseModel):
    """通用消息响应"""

    message: str


# ============== 菜品识别 ==============

class DishRecognizeRequest(BaseModel):
    """菜品识别请求"""

    image_url: str = Field(..., description="菜品图片 URL")


class DishRecognizeResponse(BaseModel):
    """菜品识别响应"""

    status: str = Field(default="success", description="状态: success/error")
    task_id: Optional[str] = Field(None, description="任务 ID（识别成功后自动创建）")
    dish_name: Optional[str] = Field(None, description="菜品名称")
    business_type: Optional[str] = Field(None, description="所属业态")
    cuisine_type: Optional[str] = Field(None, description="所属菜系")
    main_ingredients: Optional[list[str]] = Field(None, description="主要原材料")
    cooking_method: Optional[str] = Field(None, description="主要做法")
    description: Optional[str] = Field(None, description="整体详细描述")
    photo_tips: Optional[str] = Field(None, description="摄影建议")
    search_text: Optional[str] = Field(None, description="用于向量检索的文本")
    error_code: Optional[str] = Field(None, description="错误码: VIOLATION_IMAGE/NON_DISH_IMAGE/MULTIPLE_DISHES")
    error_message: Optional[str] = Field(None, description="错误信息")


class SmartSliceTaskUpdate(BaseModel):
    """更新智能成片任务"""

    dish_name: str = Field(..., max_length=100, description="菜名")
    recognized_items: list[str] = Field(default=[], description="已识别出的食材列表")


# ============== 功能配置 ==============

class SmartSliceConfigResponse(BaseModel):
    """智能成片功能配置响应"""

    # 页面配置
    subtitle: str = Field(default="", description="功能副标题")

    # 第一步配置（识别阶段）
    system_prompt: str = Field(..., description="系统提示词")
    user_template: str = Field(..., description="用户提示词模板")
    suffix: str = Field(..., description="固定后缀")
    editable_fields: list[str] = Field(..., description="用户可编辑字段")
    visible_fields: list[str] = Field(..., description="显示给客户看的字段")

    # 第二步配置（背景匹配与生成）
    background_count_x: int = Field(default=10, description="向量检索返回的背景图数量")
    select_count_max: int = Field(default=6, description="客户最多可选背景图数量")
    show_background_name: bool = Field(default=True, description="是否显示背景图名称")
    generate_prompt: str = Field(default="专业美食摄影，{dish_name}，暖色调，精美摆盘，高清细节", description="图片生成提示词模板")
    watermark_text: str = Field(default="", description="水印文字")
    watermark_position: str = Field(default="bottom-right", description="水印位置")
    watermark_opacity: int = Field(default=30, description="水印透明度 0-100%")
    watermark_enabled: bool = Field(default=True, description="是否启用预览水印")

    # 第三步配置（消费）
    coin_cost_per_image: int = Field(default=5, description="每张选中图片的积分")
    max_select_output: int = Field(default=3, description="客户最多可选输出图片数量")
    hd_enhance_coin: int = Field(default=5, description="智能高清额外积分")

    model_config = {"from_attributes": True}


class SmartSliceConfigUpdate(BaseModel):
    """智能成片功能配置更新请求"""

    # 页面配置
    subtitle: Optional[str] = Field(default=None, description="功能副标题")

    # 第一步配置
    system_prompt: Optional[str] = Field(default=None, description="系统提示词")
    user_template: Optional[str] = Field(default=None, description="用户提示词模板")
    suffix: Optional[str] = Field(default=None, description="固定后缀")
    editable_fields: Optional[list[str]] = Field(default=None, description="用户可编辑字段")
    visible_fields: Optional[list[str]] = Field(default=None, description="显示给客户看的字段")

    # 第二步配置
    background_count_x: Optional[int] = Field(default=None, ge=1, le=20, description="向量检索返回的背景图数量")
    select_count_max: Optional[int] = Field(default=None, ge=1, le=10, description="客户最多可选背景图数量")
    show_background_name: Optional[bool] = Field(default=None, description="是否显示背景图名称")
    generate_prompt: Optional[str] = Field(default=None, description="图片生成提示词模板")
    watermark_text: Optional[str] = Field(default=None, description="水印文字")
    watermark_position: Optional[str] = Field(default=None, description="水印位置")
    watermark_opacity: Optional[int] = Field(default=None, ge=0, le=100, description="水印透明度")
    watermark_enabled: Optional[bool] = Field(default=None, description="是否启用预览水印")

    # 第三步配置
    coin_cost_per_image: Optional[int] = Field(default=None, ge=0, description="每张选中图片的积分")
    max_select_output: Optional[int] = Field(default=None, ge=1, le=10, description="客户最多可选输出图片数量")
    hd_enhance_coin: Optional[int] = Field(default=None, ge=0, description="智能高清额外积分")


# ============== 消费确认（简化版，无高清） ==============

class SmartSliceConsumeRequest(BaseModel):
    """确认消费请求"""

    selected_indices: list[int] = Field(..., min_length=1, description="选择的图片索引列表")


class SmartSliceConsumeResponse(BaseModel):
    """确认消费响应"""

    success: bool
    task_id: str
    coin_cost: float = Field(..., description="消耗积分")
    balance: float = Field(..., description="剩余余额")
    selected_images: list[str] = Field(..., description="选中的图片 URL 列表")
    hd_task_id: Optional[str] = Field(default=None, description="高清任务 ID（如果有）")


# ============== 背景图库 ==============

class BackgroundImageItem(BaseModel):
    """背景图项"""

    id: str
    url: str
    tags: list[str]
    vector_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class BackgroundImageListResponse(BaseModel):
    """背景图列表响应"""

    images: list[BackgroundImageItem]
    total: int
    page: int
    page_size: int


class BackgroundImageUploadResponse(BaseModel):
    """背景图上传响应"""

    id: str
    url: str
    message: str


# ============== 任务生成 ==============

class TaskGenerateRequest(BaseModel):
    """触发生成图片请求"""

    selected_background_indices: list[int] = Field(..., min_length=1, description="选择的背景图索引列表")


class ConfirmStepRequest(BaseModel):
    """用户确认步骤请求（matching → generating）"""

    selected_background_id: str = Field(..., description="选中的背景图 ID（从背景候选列表中选择）")
    selected_background_index: int = Field(..., ge=0, description="选中的背景图索引")


class ConfirmStepResponse(BaseModel):
    """用户确认步骤响应"""

    task_id: str
    status: str
    message: str = Field(default="", description="状态消息")
    selected_background_url: str = Field(default="", description="选中的背景图 URL")


class TaskGenerateResponse(BaseModel):
    """触发生成图片响应"""

    task_id: str
    status: str
    message: str = Field(default="", description="状态消息")
    total_images: int = Field(default=0, description="本次生成图片总数")


# ============== 任务审核 ==============

class AuditTaskRequest(BaseModel):
    """审核任务请求"""

    action: str = Field(..., description="审核动作: approve(通过) / reject(拒绝)")
    reason: Optional[str] = Field(None, description="拒绝原因（拒绝时必填）")


class AuditTaskResponse(BaseModel):
    """审核任务响应"""

    success: bool
    message: str


class PendingAuditTaskResponse(BaseModel):
    """待审核任务响应"""

    tasks: list[SmartSliceTaskResponse]
    total: int
    page: int
    page_size: int
