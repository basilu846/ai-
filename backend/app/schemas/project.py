"""
项目Schema
"""
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    """创建项目请求"""
    studio_id: int
    name: str = Field(..., min_length=1, max_length=200)
    type: str = Field(default="self_research")
    leader_id: int
    member_ids: List[int] = Field(default_factory=list)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    """更新项目请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    type: Optional[str] = None
    leader_id: Optional[int] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None


class ProjectMemberItem(BaseModel):
    """项目成员项"""
    id: int
    user_id: int
    name: str
    role: str
    joined_at: datetime

    class Config:
        from_attributes = True


class ProjectDetail(BaseModel):
    """项目详情"""
    id: int
    studio_id: int
    studio_name: str
    name: str
    type: str
    leader_id: int
    leader_name: str
    description: Optional[str] = None
    status: str
    progress: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    created_by: int
    created_by_name: str
    member_count: int = 0
    task_count: int = 0
    completed_task_count: int = 0
    members: List[ProjectMemberItem] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectListItem(BaseModel):
    """项目列表项"""
    id: int
    studio_id: int
    studio_name: str
    name: str
    type: str
    leader_id: int
    leader_name: str
    status: str
    progress: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    member_count: int = 0
    task_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """项目列表响应"""
    items: List[ProjectListItem]
    total: int
    page: int
    size: int


class AddProjectMemberRequest(BaseModel):
    """添加项目成员请求"""
    user_id: int
    role: str = Field(default="member")
