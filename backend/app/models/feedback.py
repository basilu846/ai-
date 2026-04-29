"""
用户反馈模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Feedback(Base):
    """用户反馈模型"""
    __tablename__ = "feedbacks"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="反馈用户ID")
    user_name = Column(String(50), nullable=False, comment="反馈用户姓名")
    user_role = Column(Enum("student", "teacher"), nullable=False, comment="反馈用户角色")
    type = Column(Enum("feedback", "suggestion", "complaint", "other"), default="feedback",
                 nullable=False, comment="反馈类型：反馈/建议/投诉/其他")
    title = Column(String(200), nullable=False, comment="反馈标题")
    content = Column(Text, nullable=False, comment="反馈内容")
    status = Column(Enum("pending", "processing", "resolved", "rejected"), default="pending",
                   nullable=False, comment="状态：待处理/处理中/已解决/已驳回")
    reply = Column(Text, comment="管理员回复")
    replied_by = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="回复人ID")
    replied_at = Column(DateTime, comment="回复时间")
    is_anonymous = Column(Boolean, default=False, comment="是否匿名")
    contact = Column(String(100), comment="联系方式")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    user = relationship("User", foreign_keys=[user_id])
    replier = relationship("User", foreign_keys=[replied_by])


class PasswordResetRequest(Base):
    """密码重置请求模型"""
    __tablename__ = "password_reset_requests"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), comment="用户ID")
    student_id = Column(String(20), nullable=False, comment="学号/工号")
    name = Column(String(50), nullable=False, comment="姓名")
    reason = Column(Text, comment="重置原因")
    status = Column(Enum("pending", "approved", "rejected"), default="pending",
                   nullable=False, comment="状态：待处理/已通过/已驳回")
    processed_by = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"), comment="处理人ID")
    processed_at = Column(DateTime, comment="处理时间")
    admin_reply = Column(Text, comment="处理回复")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    user = relationship("User", foreign_keys=[user_id])
    processor = relationship("User", foreign_keys=[processed_by])
