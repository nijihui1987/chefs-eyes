"""用户 Schema"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """用户基础"""

    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    role: str = "user"


class UserCreate(BaseModel):
    """创建用户"""

    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    password: str = Field(..., min_length=6)
    role: str = "user"
    phone: Optional[str] = Field(None, max_length=20)
    company_name: Optional[str] = Field(None, max_length=100)
    parent_user_id: Optional[int] = None


class UserUpdate(BaseModel):
    """更新用户"""

    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    phone: Optional[str] = Field(None, max_length=20)
    company_name: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    anonymous_name: Optional[str] = Field(None, max_length=50)
    nickname: Optional[str] = Field(None, max_length=50)
    real_name: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = Field(None, max_length=50)


class UserProfileUpdate(BaseModel):
    """用户资料更新（当前用户修改自己的资料）"""

    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    company_name: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    anonymous_name: Optional[str] = Field(None, max_length=50)
    nickname: Optional[str] = Field(None, max_length=50)
    real_name: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = Field(None, max_length=50)


class PasswordChange(BaseModel):
    """修改密码"""

    old_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=6, max_length=100)


class UserResponse(BaseModel):
    """用户响应"""

    id: int
    username: str
    email: Optional[str]
    role: str
    is_active: bool
    phone: Optional[str]
    avatar: str
    company_name: Optional[str]
    notes: Optional[str]
    parent_user_id: Optional[int]
    anonymous_name: Optional[str]
    nickname: Optional[str]
    real_name: Optional[str]
    position: Optional[str]
    balance: float = 0.0  # 当前积分余额
    consumption_7d: float = 0.0  # 近7天积分消耗
    total_recharge: float = 0.0  # 累计充值金额（人民币）
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    """用户列表响应（分页）"""

    users: list[UserResponse]
    total: int
    page: int
    page_size: int


class UserDisableRequest(BaseModel):
    """禁用/启用用户请求"""

    is_active: bool
