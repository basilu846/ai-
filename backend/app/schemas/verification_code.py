"""
验证码Schema
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class VerificationCodeRequest(BaseModel):
    """请求验证码"""
    action: str = Field(..., description="操作类型")
    email: Optional[str] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, description="手机号")


class VerificationCodeVerify(BaseModel):
    """验证验证码"""
    user_id: int
    code: str = Field(..., min_length=4, max_length=10)
    action: str


class VerificationCodeResponse(BaseModel):
    """验证码响应"""
    id: int
    user_id: int
    action: str
    email: Optional[str] = None
    phone: Optional[str] = None
    is_used: bool
    is_expired: bool
    expires_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True