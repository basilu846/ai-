"""
项目成员模型
"""
from sqlalchemy import Column, BigInteger, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class ProjectMember(Base):
    """项目成员关系模型"""
    __tablename__ = "project_members"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(Enum("leader", "member"), default="member", nullable=False, comment="项目内角色")
    joined_at = Column(DateTime, server_default=func.now(), nullable=False)

    # 关联
    project = relationship("Project", back_populates="members")
    user = relationship("User", back_populates="project_memberships")
