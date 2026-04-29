"""
任务Schema
"""
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """创建任务请求"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    priority: str = Field(default="medium")
    due_date: Optional[date] = None


class TaskUpdate(BaseModel):
    """更新任务请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    priority: Optional[str] = None
    due_date: Optional[date] = None


class UpdateTaskStatusRequest(BaseModel):
    """更新任务状态请求"""
    status: str = Field(..., description="状态: pending/in_progress/done")


class TaskItem(BaseModel):
    """任务项"""
    id: int
    project_id: int
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    assignee_name: Optional[str] = None
    priority: str
    status: str
    due_date: Optional[date] = None
    completed_at: Optional[datetime] = None
    created_by: int
    created_by_name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskDetail(BaseModel):
    """任务详情"""
    id: int
    project_id: int
    project_name: str
    studio_id: int
    studio_name: str
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    assignee_name: Optional[str] = None
    priority: str
    status: str
    due_date: Optional[date] = None
    completed_at: Optional[datetime] = None
    created_by: int
    created_by_name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """任务列表响应"""
    items: List[TaskItem]
    total: int
    page: int
    size: int


class MyTaskItem(BaseModel):
    """我的任务项"""
    id: int
    project_id: int
    project_name: str
    studio_name: str
    title: str
    priority: str
    status: str
    due_date: Optional[date] = None

    class Config:
        from_attributes = True
