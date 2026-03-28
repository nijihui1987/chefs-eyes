"""视觉模型 Schema 定义"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ImageResultSchema(BaseModel):
    """图片结果"""
    url: str = Field(..., description="图片URL")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    width: int = Field(0, description="图片宽度")
    height: int = Field(0, description="图片高度")


class UsageSchema(BaseModel):
    """Token使用量"""
    prompt_tokens: int = Field(0, description="提示词token数")
    completion_tokens: int = Field(0, description="回复token数")
    total_tokens: int = Field(0, description="总token数")


# ==================== 图片生成 ====================

class ImageGenerateRequest(BaseModel):
    """图片生成请求"""
    model: Optional[str] = Field("doubao-seedream-5-0-260128", description="模型名称")
    prompt: str = Field(..., description="图片描述")
    size: Optional[str] = Field("2048x2048", description="图片尺寸")
    image: Optional[str | list[str]] = Field(None, description="参考图URL或Base64，支持多参考图（数组，最多14张）")
    watermark: Optional[bool] = Field(True, description="是否添加水印")
    response_format: Optional[str] = Field("url", description="返回格式: url 或 b64_json")
    guidance_scale: Optional[float] = Field(5.5, description="提示词权重 (1-10)", ge=1, le=10)


class ImageGenerateResponse(BaseModel):
    """图片生成响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    images: List[ImageResultSchema] = Field(default_factory=list, description="生成的图片列表")


# ==================== 图片理解 ====================

class ImageUnderstandRequest(BaseModel):
    """图片理解请求"""
    model: Optional[str] = Field("qwen-vl-plus", description="模型名称")
    image_url: str = Field(..., description="图片URL")
    question: str = Field(..., description="问题/指令")


class ImageUnderstandResponse(BaseModel):
    """图片理解响应"""
    answer: str = Field(..., description="回答内容")
    usage: UsageSchema = Field(..., description="Token使用量")


# ==================== 图像超分 ====================

class ImageEnhanceRequest(BaseModel):
    """图像超分请求"""
    image_url: str = Field(..., description="待处理图片URL")
    resolution: Optional[str] = Field("4k", description="输出分辨率: 4k 或 8k")


class ImageEnhanceResponse(BaseModel):
    """图像超分响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending, generating, done, failed")


class ImageEnhanceResultResponse(BaseModel):
    """图像超分结果响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    image: Optional[ImageResultSchema] = Field(None, description="处理后的图片")


class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    error: Optional[str] = Field(None, description="错误信息")


# ==================== 错误响应 ====================

class VisionErrorResponse(BaseModel):
    """视觉模型错误响应"""
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="错误详情")