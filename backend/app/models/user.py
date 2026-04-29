"""
用户模型
"""
from sqlalchemy import Column, BigInteger, String, Enum, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """用户模型（统一存储管理员/教师/学生）"""
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(String(20), unique=True, nullable=False, index=True, comment="学号/工号")
    password = Column(String(255), nullable=False, comment="密码哈希")
    name = Column(String(50), nullable=False, comment="真实姓名")
    role = Column(Enum("admin", "teacher", "student"), nullable=False, default="student", comment="角色")
    major = Column(String(100), comment="所属专业")
    phone = Column(String(20), comment="联系方式")
    email = Column(String(100), comment="邮箱")
    is_password_changed = Column(Boolean, default=False, nullable=False, comment="是否已改初始密码")
    is_active = Column(Boolean, default=True, nullable=False, comment="账号是否启用")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    led_studios = relationship("Studio", back_populates="teacher", foreign_keys="Studio.teacher_id")
    studio_memberships = relationship("StudioMember", back_populates="user", foreign_keys="StudioMember.user_id")
    led_projects = relationship("Project", back_populates="leader", foreign_keys="Project.leader_id")
    project_memberships = relationship("ProjectMember", back_populates="user")
    assigned_tasks = relationship("Task", back_populates="assignee", foreign_keys="Task.assignee_id")
    task_assignments = relationship("TaskAssignee", back_populates="user")
