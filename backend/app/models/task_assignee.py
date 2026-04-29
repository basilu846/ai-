"""
任务分配者模型 - 支持一个任务分配给多个学生
"""
from sqlalchemy import Column, BigInteger, Integer, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class TaskAssignee(Base):
    """任务分配关系 - 一个任务可以分配给多个学生"""
    __tablename__ = "task_assignees"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(Enum("assignee", "collaborator", "reviewer"), default="assignee", nullable=False, comment="角色")
    progress = Column(Integer, default=0, comment="个人进度(0-100)")
    status = Column(Enum("pending", "in_progress", "done"), default="pending", nullable=False)
    assigned_at = Column(DateTime, server_default=func.now(), nullable=False)
    completed_at = Column(DateTime, comment="完成时间")

    # 关联
    task = relationship("Task", back_populates="assignees")
    user = relationship("User", back_populates="task_assignments")
