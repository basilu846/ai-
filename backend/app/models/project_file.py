"""
项目资料模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class ProjectFile(Base):
    """项目资料/文件模型"""
    __tablename__ = "project_files"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False, comment="资料名称")
    file_type = Column(Enum("document", "source_code", "pdf", "video", "compressed", "other"), default="document", nullable=False, comment="文件类型")
    description = Column(Text, comment="描述")
    file_path = Column(String(500), comment="文件存储路径")
    file_size = Column(Integer, default=0, comment="文件大小(bytes)")
    upload_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="上传人ID")
    download_count = Column(Integer, default=0, comment="下载次数")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    project = relationship("Project")
    uploader = relationship("User", foreign_keys=[upload_by])
