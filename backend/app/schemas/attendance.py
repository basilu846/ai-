"""
考勤管理Schema
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field


class AttendanceCreate(BaseModel):
    """创建考勤记录请求"""
    user_id: int
    studio_id: int
    date: datetime
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    status: str = Field(default="present")
    remark: Optional[str] = None


class AttendanceUpdate(BaseModel):
    """更新考勤记录请求"""
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    status: Optional[str] = None
    remark: Optional[str] = None


class AttendanceResponse(BaseModel):
    """考勤记录响应"""
    id: int
    user_id: int
    user_name: Optional[str] = None
    student_id: Optional[str] = None
    studio_id: int
    studio_name: Optional[str] = None
    date: datetime
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    status: str
    duration_hours: int
    remark: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ScheduleCreate(BaseModel):
    """创建排班请求"""
    studio_id: int
    user_id: int
    date: datetime
    start_time: datetime
    end_time: datetime


class ScheduleUpdate(BaseModel):
    """更新排班请求"""
    date: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_active: Optional[bool] = None


class ScheduleResponse(BaseModel):
    """排班响应"""
    id: int
    studio_id: int
    studio_name: Optional[str] = None
    user_id: int
    user_name: Optional[str] = None
    date: datetime
    start_time: datetime
    end_time: datetime
    is_active: bool
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    """考勤统计响应"""
    user_id: int
    user_name: Optional[str] = None
    studio_id: int
    studio_name: Optional[str] = None
    year: int
    month: int
    total_days: int
    present_days: int
    absent_days: int
    late_count: int
    leave_count: int
    early_count: int
    total_hours: int

    class Config:
        from_attributes = True


class AttendanceListResponse(BaseModel):
    """考勤列表响应"""
    items: List[AttendanceResponse]
    total: int
    page: int
    size: int


class ScheduleListResponse(BaseModel):
    """排班列表响应"""
    items: List[ScheduleResponse]
    total: int
    page: int
    size: int