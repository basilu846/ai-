"""
项目资料Schema
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class ProjectFileCreate(BaseModel):
    """上传资料请求"""
    name: str = Field(..., min_length=1, max_length=200)
    file_type: str = Field(default="document")  # document, source_code, pdf, video, compressed, other
    description: Optional[str] = None
    file_path: Optional[str] = None


class ProjectFileResponse(BaseModel):
    """资料响应"""
    id: int
    project_id: int
    name: str
    file_type: str
    description: Optional[str] = None
    file_path: Optional[str] = None
    file_size: int = 0
    upload_by: int
    uploader_name: str = ""
    download_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectFileListResponse(BaseModel):
    """资料列表响应"""
    items: List[ProjectFileResponse]
    total: int
    page: int
    size: int
