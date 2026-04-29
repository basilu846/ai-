"""
公告与消息Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class AnnouncementCreate(BaseModel):
    """创建公告请求"""
    title: str = Field(..., max_length=200)
    content: str
    category: str = Field(default="general")
    cover_image: Optional[str] = None
    attachments: Optional[str] = None
    is_top: bool = Field(default=False)
    is_banner: bool = Field(default=False)


class AnnouncementUpdate(BaseModel):
    """更新公告请求"""
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    category: Optional[str] = None
    cover_image: Optional[str] = None
    attachments: Optional[str] = None
    is_top: Optional[bool] = None
    is_banner: Optional[bool] = None


class AnnouncementResponse(BaseModel):
    """公告响应"""
    id: int
    title: str
    content: str
    category: str
    cover_image: Optional[str] = None
    attachments: Optional[str] = None
    is_top: bool
    is_banner: bool
    view_count: int
    publisher_id: int
    publisher_name: Optional[str] = None
    published_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnnouncementListResponse(BaseModel):
    """公告列表响应"""
    items: List[AnnouncementResponse]
    total: int
    page: int
    size: int


class MessageCreate(BaseModel):
    """发送消息请求"""
    receiver_id: int
    title: str = Field(..., max_length=200)
    content: str
    type: str = Field(default="personal")
    related_id: Optional[int] = None


class MessageGroupCreate(BaseModel):
    """群发消息请求"""
    title: str = Field(..., max_length=200)
    content: str
    type: str = Field(default="custom")
    studio_id: Optional[int] = None
    target_user_ids: Optional[List[int]] = None


class MessageResponse(BaseModel):
    """消息响应"""
    id: int
    sender_id: int
    sender_name: Optional[str] = None
    receiver_id: int
    receiver_name: Optional[str] = None
    title: str
    content: str
    type: str
    is_read: bool
    related_id: Optional[int] = None
    read_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    """消息列表响应"""
    items: List[MessageResponse]
    total: int
    page: int
    size: int