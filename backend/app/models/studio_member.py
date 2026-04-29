"""
工作室成员模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class StudioMember(Base):
    """工作室成员关系模型"""
    __tablename__ = "studio_members"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="审核前为NULL")
    student_id = Column(String(20), nullable=False, index=True, comment="申请学号")
    name = Column(String(50), nullable=False, comment="申请姓名")
    apply_reason = Column(Text, comment="申请理由")
    status = Column(Enum("pending", "approved", "rejected"), default="pending", nullable=False)
    reject_reason = Column(String(255), comment="拒绝原因")
    reviewed_by = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="审核人ID")
    reviewed_at = Column(DateTime, comment="审核时间")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="members")
    user = relationship("User", back_populates="studio_memberships", foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by])
