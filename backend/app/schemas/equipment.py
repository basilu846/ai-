"""
设备管理Schema
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class EquipmentCreate(BaseModel):
    """创建设备请求"""
    studio_id: int
    name: str = Field(..., max_length=100)
    category: str = Field(default="other")
    model: Optional[str] = Field(None, max_length=100)
    serial_number: Optional[str] = Field(None, max_length=100)
    purchase_date: Optional[datetime] = None
    price: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None


class EquipmentUpdate(BaseModel):
    """更新设备请求"""
    name: Optional[str] = Field(None, max_length=100)
    category: Optional[str] = None
    model: Optional[str] = Field(None, max_length=100)
    serial_number: Optional[str] = Field(None, max_length=100)
    purchase_date: Optional[datetime] = None
    price: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    status: Optional[str] = None


class ReservationCreate(BaseModel):
    """创建设备预约请求"""
    equipment_id: int
    start_time: datetime
    end_time: datetime
    purpose: Optional[str] = None


class ReservationUpdate(BaseModel):
    """更新设备预约请求"""
    status: Optional[str] = None
    approver_remark: Optional[str] = None
    actual_return_time: Optional[datetime] = None


class EquipmentResponse(BaseModel):
    """设备响应"""
    id: int
    studio_id: int
    studio_name: Optional[str] = None
    name: str
    category: str
    model: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[datetime] = None
    price: Optional[str] = None
    status: str
    location: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReservationResponse(BaseModel):
    """设备预约响应"""
    id: int
    equipment_id: int
    equipment_name: Optional[str] = None
    user_id: int
    user_name: Optional[str] = None
    start_time: datetime
    end_time: datetime
    purpose: Optional[str] = None
    status: str
    approver_id: Optional[int] = None
    approver_name: Optional[str] = None
    approver_remark: Optional[str] = None
    actual_return_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EquipmentListResponse(BaseModel):
    """设备列表响应"""
    items: List[EquipmentResponse]
    total: int
    page: int
    size: int


class ReservationListResponse(BaseModel):
    """预约列表响应"""
    items: List[ReservationResponse]
    total: int
    page: int
    size: int