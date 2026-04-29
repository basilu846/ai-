"""
成果展示模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Achievement(Base):
    """成果展示模型"""
    __tablename__ = "achievements"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="所属工作室ID")
    title = Column(String(200), nullable=False, comment="成果标题")
    description = Column(Text, comment="成果描述")
    category = Column(Enum("project", "competition", "paper", "patent", "other"), default="project",
                      nullable=False, comment="成果类别：项目/竞赛/论文/专利/其他")
    cover_image = Column(String(500), comment="封面图片URL")
    images = Column(Text, comment="成果图片JSON数组")
    attachments = Column(Text, comment="附件JSON数组")
    project_id = Column(BigInteger, ForeignKey("projects.id"), comment="关联项目ID")
    author_ids = Column(Text, comment="作者ID列表JSON")
    author_names = Column(String(500), comment="作者姓名列表")
    result = Column(Text, comment="成果结果/获奖信息")
    publish_time = Column(DateTime, comment="发布时间")
    view_count = Column(Integer, default=0, nullable=False, comment="浏览次数")
    status = Column(Enum("draft", "published", "archived"), default="draft",
                    nullable=False, comment="状态：草稿/已发布/已归档")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="achievements")
    project = relationship("Project")
    creator = relationship("User", foreign_keys=[created_by])