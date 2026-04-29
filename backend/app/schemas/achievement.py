"""
成果展示Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class AchievementCreate(BaseModel):
    """创建成果请求"""
    studio_id: int
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    category: str = Field(default="project")
    cover_image: Optional[str] = None
    images: Optional[str] = None
    attachments: Optional[str] = None
    project_id: Optional[int] = None
    author_ids: Optional[str] = None
    author_names: Optional[str] = None
    result: Optional[str] = None
    publish_time: Optional[datetime] = None


class AchievementUpdate(BaseModel):
    """更新成果请求"""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    cover_image: Optional[str] = None
    images: Optional[str] = None
    attachments: Optional[str] = None
    author_ids: Optional[str] = None
    author_names: Optional[str] = None
    result: Optional[str] = None
    publish_time: Optional[datetime] = None
    status: Optional[str] = None


class AchievementResponse(BaseModel):
    """成果响应"""
    id: int
    studio_id: int
    studio_name: Optional[str] = None
    title: str
    description: Optional[str] = None
    category: str
    cover_image: Optional[str] = None
    images: Optional[str] = None
    attachments: Optional[str] = None
    project_id: Optional[int] = None
    project_name: Optional[str] = None
    author_ids: Optional[str] = None
    author_names: Optional[str] = None
    result: Optional[str] = None
    publish_time: Optional[datetime] = None
    view_count: int
    status: str
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AchievementListResponse(BaseModel):
    """成果列表响应"""
    items: List[AchievementResponse]
    total: int
    page: int
    size: int