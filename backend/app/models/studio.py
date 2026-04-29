"""
工作室模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Studio(Base):
    """工作室模型"""
    __tablename__ = "studios"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, comment="工作室名称")
    major = Column(String(100), nullable=False, comment="所属专业")
    teacher_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="负责人ID")
    description = Column(Text, comment="工作室简介")
    status = Column(Enum("active", "inactive"), default="active", nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    teacher = relationship("User", back_populates="led_studios", foreign_keys=[teacher_id])
    members = relationship("StudioMember", back_populates="studio", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="studio", cascade="all, delete-orphan")
    recruitments = relationship("Recruitment", back_populates="studio", cascade="all, delete-orphan")
    achievements = relationship("Achievement", back_populates="studio", cascade="all, delete-orphan")
    competitions = relationship("Competition", back_populates="studio", cascade="all, delete-orphan")
    equipment = relationship("Equipment", back_populates="studio", cascade="all, delete-orphan")
    attendances = relationship("Attendance", back_populates="studio", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="studio", cascade="all, delete-orphan")
    attendance_statistics = relationship("AttendanceStatistics", back_populates="studio", cascade="all, delete-orphan")
