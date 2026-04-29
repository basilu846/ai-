"""
工作室成员Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ReviewApplicationRequest(BaseModel):
    """审核申请请求"""
    action: str = Field(..., description="操作: approve/reject")
    reject_reason: Optional[str] = Field(None, max_length=255, description="拒绝原因(拒绝时必填)")


class StudioMemberItem(BaseModel):
    """工作室成员项"""
    id: int
    studio_id: int
    user_id: Optional[int] = None
    student_id: str
    name: str
    apply_reason: Optional[str] = None
    status: str
    reject_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationItem(BaseModel):
    """申请项(带工作室信息)"""
    id: int
    studio_id: int
    studio_name: str
    student_id: str
    name: str
    apply_reason: Optional[str] = None
    status: str
    reject_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationListResponse(BaseModel):
    """申请列表响应"""
    items: List[ApplicationItem]
    total: int
    page: int
    size: int
