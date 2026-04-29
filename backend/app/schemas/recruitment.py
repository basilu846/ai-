"""
招新管理Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class RecruitmentCreate(BaseModel):
    """创建招新请求"""
    studio_id: int
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    requirements: Optional[str] = None
    recruitment_count: int = Field(default=0, ge=0)
    start_time: datetime
    end_time: datetime
    interview_time: Optional[datetime] = None


class RecruitmentUpdate(BaseModel):
    """更新招新请求"""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    requirements: Optional[str] = None
    recruitment_count: Optional[int] = Field(None, ge=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    interview_time: Optional[datetime] = None
    status: Optional[str] = None


class ApplicantCreate(BaseModel):
    """创建报名请求"""
    recruitment_id: int
    self_introduction: Optional[str] = None
    experience: Optional[str] = None


class ApplicantUpdate(BaseModel):
    """更新报名状态请求"""
    status: Optional[str] = None
    interview_score: Optional[int] = Field(None, ge=0, le=100)
    interview_feedback: Optional[str] = None
    interview_result: Optional[str] = None


class RecruitmentResponse(BaseModel):
    """招新响应"""
    id: int
    studio_id: int
    studio_name: Optional[str] = None
    title: str
    description: Optional[str] = None
    requirements: Optional[str] = None
    recruitment_count: int
    start_time: datetime
    end_time: datetime
    interview_time: Optional[datetime] = None
    status: str
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime
    applicant_count: int = 0

    class Config:
        from_attributes = True


class ApplicantResponse(BaseModel):
    """报名响应"""
    id: int
    recruitment_id: int
    user_id: int
    name: str
    student_id: str
    major: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    self_introduction: Optional[str] = None
    experience: Optional[str] = None
    status: str
    interview_score: Optional[int] = None
    interview_feedback: Optional[str] = None
    interview_result: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RecruitmentListResponse(BaseModel):
    """招新列表响应"""
    items: List[RecruitmentResponse]
    total: int
    page: int
    size: int