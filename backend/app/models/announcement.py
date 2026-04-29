"""
公告与消息模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Announcement(Base):
    """全院公告模型"""
    __tablename__ = "announcements"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="公告标题")
    content = Column(Text, nullable=False, comment="公告内容")
    category = Column(Enum("general", "recruitment", "competition", "activity", "notice"), default="general",
                     nullable=False, comment="类别：普通/招新/竞赛/活动/通知")
    cover_image = Column(String(500), comment="封面图片")
    attachments = Column(Text, comment="附件JSON数组")
    is_top = Column(Boolean, default=False, nullable=False, comment="是否置顶")
    is_banner = Column(Boolean, default=False, nullable=False, comment="是否展示为横幅")
    view_count = Column(Integer, default=0, nullable=False, comment="浏览次数")
    publisher_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="发布人ID")
    published_at = Column(DateTime, comment="发布时间")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    publisher = relationship("User", foreign_keys=[publisher_id])


class Message(Base):
    """站内消息模型"""
    __tablename__ = "messages"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    sender_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="发送人ID")
    receiver_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="接收人ID")
    title = Column(String(200), nullable=False, comment="消息标题")
    content = Column(Text, nullable=False, comment="消息内容")
    type = Column(Enum("system", "personal", "notice", "task", "recruitment"), default="personal",
                 nullable=False, comment="类型：系统/个人/通知/任务/招新")
    is_read = Column(Boolean, default=False, nullable=False, comment="是否已读")
    is_deleted = Column(Boolean, default=False, nullable=False, comment="是否删除")
    related_id = Column(BigInteger, comment="关联ID（如项目ID、任务ID等）")
    read_at = Column(DateTime, comment="阅读时间")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # 关联
    sender = relationship("User", foreign_keys=[sender_id])
    receiver = relationship("User", foreign_keys=[receiver_id])


class MessageGroup(Base):
    """消息群组模型（用于群发消息）"""
    __tablename__ = "message_groups"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="群组名称/消息标题")
    content = Column(Text, nullable=False, comment="消息内容")
    type = Column(Enum("studio", "all_teachers", "all_students", "custom"), default="custom",
                 nullable=False, comment="发送范围：工作室/全体教师/全体学生/自定义")
    sender_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="发送人ID")
    studio_id = Column(BigInteger, ForeignKey("studios.id"), comment="工作室ID（type为studio时使用）")
    target_user_ids = Column(Text, comment="自定义目标用户ID列表JSON")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # 关联
    sender = relationship("User", foreign_keys=[sender_id])
    studio = relationship("Studio", foreign_keys=[studio_id])