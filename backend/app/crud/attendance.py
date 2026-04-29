"""
考勤管理CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime
from app.models.attendance import Attendance, Schedule, AttendanceStatistics


class AttendanceCRUD:
    """考勤CRUD操作类"""

    @staticmethod
    def get_attendance_list(db: Session, page: int = 1, size: int = 10,
                           user_id: Optional[int] = None, studio_id: Optional[int] = None,
                           start_date: Optional[str] = None, end_date: Optional[str] = None,
                           status: Optional[str] = None) -> Tuple[List, int]:
        """获取考勤记录列表"""
        query = db.query(Attendance)

        if user_id:
            query = query.filter(Attendance.user_id == user_id)
        if studio_id:
            query = query.filter(Attendance.studio_id == studio_id)
        if start_date:
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            query = query.filter(Attendance.date <= end_date)
        if status:
            query = query.filter(Attendance.status == status)

        total = query.count()
        items = query.order_by(desc(Attendance.date)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create_attendance(db: Session, request) -> Attendance:
        """创建考勤记录"""
        # 计算时长
        duration_hours = 0
        if request.check_in_time and request.check_out_time:
            delta = request.check_out_time - request.check_in_time
            duration_hours = int(delta.total_seconds() / 3600)

        attendance = Attendance(
            user_id=request.user_id,
            studio_id=request.studio_id,
            date=request.date,
            check_in_time=request.check_in_time,
            check_out_time=request.check_out_time,
            status=request.status,
            duration_hours=duration_hours,
            remark=request.remark
        )
        db.add(attendance)
        db.commit()
        db.refresh(attendance)
        return attendance

    @staticmethod
    def update_attendance(db: Session, record_id: int, request) -> bool:
        """更新考勤记录"""
        attendance = db.query(Attendance).filter(Attendance.id == record_id).first()
        if not attendance:
            return False

        update_data = request.model_dump(exclude_unset=True)

        # 重新计算时长
        check_in = update_data.get('check_in_time', attendance.check_in_time)
        check_out = update_data.get('check_out_time', attendance.check_out_time)
        if check_in and check_out:
            delta = check_out - check_in
            update_data['duration_hours'] = int(delta.total_seconds() / 3600)

        for key, value in update_data.items():
            if hasattr(attendance, key):
                setattr(attendance, key, value)

        db.commit()
        return True

    @staticmethod
    def check_in(db: Session, user_id: int) -> Tuple[bool, str]:
        """签到"""
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        # 检查今天是否已签到
        existing = db.query(Attendance).filter(
            Attendance.user_id == user_id,
            Attendance.date >= today_start
        ).first()

        if existing:
            if existing.check_in_time:
                return False, "今日已签到"
            existing.check_in_time = now
            db.commit()
            return True, "签到成功"

        # 获取用户的第一个工作室
        from app.models.studio_member import StudioMember
        membership = db.query(StudioMember).filter(
            StudioMember.user_id == user_id,
            StudioMember.status == "approved"
        ).first()

        if not membership:
            return False, "未找到您的工作室信息"

        attendance = Attendance(
            user_id=user_id,
            studio_id=membership.studio_id,
            date=today_start,
            check_in_time=now,
            status="present"
        )
        db.add(attendance)
        db.commit()
        return True, "签到成功"

    @staticmethod
    def check_out(db: Session, user_id: int) -> Tuple[bool, str]:
        """签退"""
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        attendance = db.query(Attendance).filter(
            Attendance.user_id == user_id,
            Attendance.date >= today_start
        ).first()

        if not attendance:
            return False, "今日未签到"

        if attendance.check_out_time:
            return False, "今日已签退"

        attendance.check_out_time = now
        if attendance.check_in_time:
            delta = now - attendance.check_in_time
            attendance.duration_hours = int(delta.total_seconds() / 3600)
        db.commit()
        return True, "签退成功"

    # 排班管理
    @staticmethod
    def get_schedule_list(db: Session, page: int = 1, size: int = 10,
                          studio_id: Optional[int] = None, user_id: Optional[int] = None,
                          start_date: Optional[str] = None, end_date: Optional[str] = None) -> Tuple[List, int]:
        """获取排班列表"""
        query = db.query(Schedule).filter(Schedule.is_active == True)

        if studio_id:
            query = query.filter(Schedule.studio_id == studio_id)
        if user_id:
            query = query.filter(Schedule.user_id == user_id)
        if start_date:
            query = query.filter(Schedule.date >= start_date)
        if end_date:
            query = query.filter(Schedule.date <= end_date)

        total = query.count()
        items = query.order_by(Schedule.date).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create_schedule(db: Session, request, user_id: int) -> Schedule:
        """创建排班"""
        schedule = Schedule(
            studio_id=request.studio_id,
            user_id=request.user_id,
            date=request.date,
            start_time=request.start_time,
            end_time=request.end_time,
            created_by=user_id
        )
        db.add(schedule)
        db.commit()
        db.refresh(schedule)
        return schedule

    @staticmethod
    def update_schedule(db: Session, schedule_id: int, request) -> bool:
        """更新排班"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        if not schedule:
            return False

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(schedule, key):
                setattr(schedule, key, value)

        db.commit()
        return True

    @staticmethod
    def delete_schedule(db: Session, schedule_id: int) -> bool:
        """删除排班"""
        schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
        if not schedule:
            return False
        schedule.is_active = False
        db.commit()
        return True

    # 考勤统计
    @staticmethod
    def get_statistics(db: Session, user_id: Optional[int] = None, studio_id: Optional[int] = None,
                       year: Optional[int] = None, month: Optional[int] = None) -> List[dict]:
        """获取考勤统计"""
        query = db.query(AttendanceStatistics)

        if user_id:
            query = query.filter(AttendanceStatistics.user_id == user_id)
        if studio_id:
            query = query.filter(AttendanceStatistics.studio_id == studio_id)
        if year:
            query = query.filter(AttendanceStatistics.year == year)
        if month:
            query = query.filter(AttendanceStatistics.month == month)

        stats = query.all()

        result = []
        for s in stats:
            result.append({
                "user_id": s.user_id,
                "user_name": s.user.name if s.user else None,
                "studio_id": s.studio_id,
                "studio_name": s.studio.name if s.studio else None,
                "year": s.year,
                "month": s.month,
                "total_days": s.total_days,
                "present_days": s.present_days,
                "absent_days": s.absent_days,
                "late_count": s.late_count,
                "leave_count": s.leave_count,
                "early_count": s.early_count,
                "total_hours": s.total_hours
            })

        return result

    @staticmethod
    def get_summary(db: Session, studio_id: Optional[int] = None) -> dict:
        """获取考勤统计汇总"""
        from app.models.user import User
        from app.models.studio_member import StudioMember

        query = db.query(Attendance)

        if studio_id:
            query = query.filter(Attendance.studio_id == studio_id)

        attendances = query.all()

        total_count = len(attendances)
        present_count = sum(1 for a in attendances if a.status == "present")
        absent_count = sum(1 for a in attendances if a.status == "absent")
        late_count = sum(1 for a in attendances if a.status == "late")

        return {
            "total_records": total_count,
            "present_count": present_count,
            "absent_count": absent_count,
            "late_count": late_count
        }


attendance_crud = AttendanceCRUD()