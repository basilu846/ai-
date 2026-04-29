"""
项目模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, Date, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Project(Base):
    """项目模型"""
    __tablename__ = "projects"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False, comment="项目名称")
    type = Column(Enum("self_research", "enterprise"), default="self_research", nullable=False, comment="项目类型")
    leader_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="学生负责人ID")
    description = Column(Text, comment="项目描述")
    status = Column(Enum("not_started", "ongoing", "done", "archived"), default="not_started", nullable=False)
    progress = Column(Integer, default=0, nullable=False, comment="进度百分比(0-100)")
    start_date = Column(Date, comment="计划开始时间")
    end_date = Column(Date, comment="计划结束时间")
    actual_end_date = Column(Date, comment="实际结束时间")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="projects")
    leader = relationship("User", back_populates="led_projects", foreign_keys=[leader_id])
    creator = relationship("User", foreign_keys=[created_by])
    members = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
