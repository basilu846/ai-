"""
考勤管理API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.attendance import (
    AttendanceCreate, AttendanceUpdate, AttendanceResponse, AttendanceListResponse,
    ScheduleCreate, ScheduleUpdate, ScheduleResponse, ScheduleListResponse,
    StatisticsResponse
)
from app.schemas.common import ResponseModel
from app.crud.attendance import attendance_crud

router = APIRouter(prefix="/attendance", tags=["考勤管理"])


@router.get("/records", response_model=ResponseModel[AttendanceListResponse])
def get_attendance_list(
    user_id: Optional[int] = Query(None, description="用户ID"),
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考勤记录列表"""
    # 学生只能查看自己的考勤
    if current_user.role == "student":
        user_id = current_user.id
    items, total = attendance_crud.get_attendance_list(db, page, size, user_id, studio_id, start_date, end_date, status)

    result = []
    for item in items:
        result.append({
            **AttendanceResponse.model_validate(item).model_dump(),
            "user_name": item.user.name if item.user else None,
            "student_id": item.user.student_id if item.user else None,
            "studio_name": item.studio.name if item.studio else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.post("/records", response_model=ResponseModel)
def create_attendance(request: AttendanceCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建考勤记录（管理员/教师）"""
    attendance = attendance_crud.create_attendance(db, request)
    return ResponseModel(message="考勤记录创建成功", data={"id": attendance.id})


@router.put("/records/{record_id}", response_model=ResponseModel)
def update_attendance(record_id: int, request: AttendanceUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新考勤记录（管理员/教师）"""
    success = attendance_crud.update_attendance(db, record_id, request)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="考勤记录不存在")
    return ResponseModel(message="考勤记录更新成功")


@router.post("/check-in", response_model=ResponseModel)
def check_in(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """签到（学生）"""
    success, message = attendance_crud.check_in(db, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return ResponseModel(message=message)


@router.post("/check-out", response_model=ResponseModel)
def check_out(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """签退（学生）"""
    success, message = attendance_crud.check_out(db, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return ResponseModel(message=message)


# 排班管理
@router.get("/schedules", response_model=ResponseModel[ScheduleListResponse])
def get_schedule_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    user_id: Optional[int] = Query(None, description="用户ID"),
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取排班列表"""
    items, total = attendance_crud.get_schedule_list(db, page, size, studio_id, user_id, start_date, end_date)

    result = []
    for item in items:
        result.append({
            **ScheduleResponse.model_validate(item).model_dump(),
            "studio_name": item.studio.name if item.studio else None,
            "user_name": item.user.name if item.user else None,
            "creator_name": item.creator.name if item.creator else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.post("/schedules", response_model=ResponseModel)
def create_schedule(request: ScheduleCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建排班（管理员/教师）"""
    schedule = attendance_crud.create_schedule(db, request, current_user.id)
    return ResponseModel(message="排班创建成功", data={"id": schedule.id})


@router.put("/schedules/{schedule_id}", response_model=ResponseModel)
def update_schedule(schedule_id: int, request: ScheduleUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新排班（管理员/教师）"""
    success = attendance_crud.update_schedule(db, schedule_id, request)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="排班不存在")
    return ResponseModel(message="排班更新成功")


@router.delete("/schedules/{schedule_id}", response_model=ResponseModel)
def delete_schedule(schedule_id: int, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """删除排班（管理员/教师）"""
    success = attendance_crud.delete_schedule(db, schedule_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="排班不存在")
    return ResponseModel(message="排班删除成功")


# 考勤统计
@router.get("/statistics", response_model=ResponseModel)
def get_statistics(
    user_id: Optional[int] = Query(None, description="用户ID"),
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    year: Optional[int] = Query(None, description="年份"),
    month: Optional[int] = Query(None, description="月份"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考勤统计数据"""
    # 学生只能查看自己的统计
    if current_user.role == "student":
        user_id = current_user.id
    stats = attendance_crud.get_statistics(db, user_id, studio_id, year, month)
    return ResponseModel(data=stats)


@router.get("/statistics/summary", response_model=ResponseModel)
def get_statistics_summary(studio_id: Optional[int] = Query(None), current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """获取考勤统计汇总（教师/管理员）"""
    summary = attendance_crud.get_summary(db, studio_id)
    return ResponseModel(data=summary)