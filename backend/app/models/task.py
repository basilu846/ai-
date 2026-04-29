"""
任务模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Task(Base):
    """任务模型"""
    __tablename__ = "tasks"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False, comment="任务标题")
    description = Column(Text, comment="任务描述")
    assignee_id = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="指派给学生ID")
    priority = Column(Enum("high", "medium", "low"), default="medium", nullable=False)
    status = Column(Enum("pending", "in_progress", "done"), default="pending", nullable=False)
    due_date = Column(Date, comment="截止日期")
    completed_at = Column(DateTime, comment="完成时间")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", back_populates="assigned_tasks", foreign_keys=[assignee_id])
    assignees = relationship("TaskAssignee", back_populates="task", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])
