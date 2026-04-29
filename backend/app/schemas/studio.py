"""
工作室Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class StudioApplyRequest(BaseModel):
    """游客申请加入工作室请求"""
    student_id: str = Field(..., min_length=1, max_length=20, description="学号")
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    apply_reason: Optional[str] = Field(None, description="申请理由")


class StudioCreate(BaseModel):
    """创建工作室请求"""
    name: str = Field(..., min_length=1, max_length=100)
    major: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class StudioUpdate(BaseModel):
    """更新工作室请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    major: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    status: Optional[str] = None


class StudioDetail(BaseModel):
    """工作室详情"""
    id: int
    name: str
    major: str
    teacher_id: int
    teacher_name: str
    description: Optional[str] = None
    status: str
    member_count: int = 0
    project_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class StudioListItem(BaseModel):
    """工作室列表项"""
    id: int
    name: str
    major: str
    teacher_name: str
    member_count: int = 0
    description: Optional[str] = None

    class Config:
        from_attributes = True


class StudioListResponse(BaseModel):
    """工作室列表响应"""
    items: List[StudioListItem]
    total: int
    page: int
    size: int


class MyStudioItem(BaseModel):
    """我的工作室项"""
    id: int
    name: str
    major: str
    teacher_name: str
    role: str  # teacher/member
    joined_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ApplicationItem(BaseModel):
    """申请项"""
    id: int
    studio_id: int
    studio_name: str
    student_id: str
    name: str
    apply_reason: Optional[str] = None
    status: str  # pending/approved/rejected
    reject_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationDetail(BaseModel):
    """申请详情"""
    id: int
    studio_id: int
    studio_name: str
    student_id: str
    student_name: str
    student_email: Optional[str] = None
    student_phone: Optional[str] = None
    apply_reason: Optional[str] = None
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ApplicationListResponse(BaseModel):
    """申请列表响应"""
    items: List[ApplicationItem]
    total: int
    page: int
    size: int
