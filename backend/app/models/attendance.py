"""
考勤管理模型
"""
from sqlalchemy import Column, BigInteger, String, Enum, DateTime, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Attendance(Base):
    """考勤记录模型"""
    __tablename__ = "attendances"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="用户ID")
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="工作室ID")
    date = Column(DateTime, nullable=False, comment="考勤日期")
    check_in_time = Column(DateTime, comment="签到时间")
    check_out_time = Column(DateTime, comment="签退时间")
    status = Column(Enum("absent", "present", "late", "leave", "early"), default="present",
                    nullable=False, comment="状态：缺勤/出勤/迟到/请假/早退")
    duration_hours = Column(Integer, default=0, comment="出勤时长(小时)")
    remark = Column(String(500), comment="备注说明")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    user = relationship("User", foreign_keys=[user_id])
    studio = relationship("Studio", back_populates="attendances")


class Schedule(Base):
    """值班排班模型"""
    __tablename__ = "schedules"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="工作室ID")
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="值班人ID")
    date = Column(DateTime, nullable=False, comment="值班日期")
    start_time = Column(DateTime, nullable=False, comment="值班开始时间")
    end_time = Column(DateTime, nullable=False, comment="值班结束时间")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否有效")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="schedules")
    user = relationship("User", foreign_keys=[user_id])
    creator = relationship("User", foreign_keys=[created_by])


class AttendanceStatistics(Base):
    """考勤统计模型"""
    __tablename__ = "attendance_statistics"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="用户ID")
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="工作室ID")
    year = Column(Integer, nullable=False, comment="统计年份")
    month = Column(Integer, nullable=False, comment="统计月份")
    total_days = Column(Integer, default=0, comment="应出勤天数")
    present_days = Column(Integer, default=0, comment="实际出勤天数")
    absent_days = Column(Integer, default=0, comment="缺勤天数")
    late_count = Column(Integer, default=0, comment="迟到次数")
    leave_count = Column(Integer, default=0, comment="请假次数")
    early_count = Column(Integer, default=0, comment="早退次数")
    total_hours = Column(Integer, default=0, comment="总出勤时长(小时)")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    user = relationship("User", foreign_keys=[user_id])
    studio = relationship("Studio", back_populates="attendance_statistics")