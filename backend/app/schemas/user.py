"""
用户Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """登录请求"""
    account: str = Field(..., min_length=1, max_length=50, description="账号(学号/工号)")
    password: str = Field(..., min_length=1, max_length=100, description="密码")


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    token_type: str = "bearer"
    is_password_changed: bool
    user_info: "UserInfo"


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., min_length=6, max_length=50, description="新密码")


class UserCreate(BaseModel):
    """创建用户请求"""
    student_id: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=50)
    role: str = Field(default="student")
    major: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)


class UserUpdate(BaseModel):
    """更新用户请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    major: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None


class UserInfo(BaseModel):
    """用户信息"""
    id: int
    student_id: str
    name: str
    role: str
    major: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    is_password_changed: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserListItem(BaseModel):
    """用户列表项"""
    id: int
    student_id: str
    name: str
    role: str
    major: Optional[str] = None
    is_active: bool
    created_at: datetime
    studio_count: int = 0
    project_count: int = 0

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """用户列表响应"""
    items: List[UserListItem]
    total: int
    page: int
    size: int


# 解决循环引用
LoginResponse.model_rebuild()
