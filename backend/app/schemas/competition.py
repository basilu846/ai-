"""
竞赛管理Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CompetitionCreate(BaseModel):
    """创建竞赛请求"""
    studio_id: int
    name: str = Field(..., max_length=200)
    level: str = Field(default="school")
    organizer: Optional[str] = None
    registration_deadline: Optional[datetime] = None
    contest_time: Optional[datetime] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    award_level: Optional[str] = None


class CompetitionUpdate(BaseModel):
    """更新竞赛请求"""
    name: Optional[str] = Field(None, max_length=200)
    level: Optional[str] = None
    organizer: Optional[str] = None
    registration_deadline: Optional[datetime] = None
    contest_time: Optional[datetime] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    award_level: Optional[str] = None
    status: Optional[str] = None


class TeamCreate(BaseModel):
    """创建团队请求"""
    competition_id: int
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    member_ids: Optional[List[int]] = None


class TeamUpdate(BaseModel):
    """更新团队请求"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    status: Optional[str] = None
    award_result: Optional[str] = None
    final_score: Optional[int] = Field(None, ge=0)
    rank: Optional[int] = Field(None, ge=0)


class ProgressCreate(BaseModel):
    """创建进度报告请求"""
    team_id: int
    title: str = Field(..., max_length=200)
    content: str
    progress: int = Field(default=0, ge=0, le=100)
    attachments: Optional[str] = None


class ProgressUpdate(BaseModel):
    """更新进度报告请求"""
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    attachments: Optional[str] = None


class CompetitionResponse(BaseModel):
    """竞赛响应"""
    id: int
    studio_id: int
    studio_name: Optional[str] = None
    name: str
    level: str
    organizer: Optional[str] = None
    registration_deadline: Optional[datetime] = None
    contest_time: Optional[datetime] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    award_level: Optional[str] = None
    status: str
    team_count: int = 0
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TeamResponse(BaseModel):
    """团队响应"""
    id: int
    competition_id: int
    name: str
    leader_id: int
    leader_name: Optional[str] = None
    description: Optional[str] = None
    status: str
    award_result: Optional[str] = None
    final_score: Optional[int] = None
    rank: Optional[int] = None
    project_id: Optional[int] = None
    member_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class ProgressResponse(BaseModel):
    """进度响应"""
    id: int
    team_id: int
    title: str
    content: str
    progress: int
    attachments: Optional[str] = None
    submit_by: int
    submitter_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CompetitionListResponse(BaseModel):
    """竞赛列表响应"""
    items: List[CompetitionResponse]
    total: int
    page: int
    size: int