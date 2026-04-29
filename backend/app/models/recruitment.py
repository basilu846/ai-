"""
招新管理模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Recruitment(Base):
    """招新管理模型"""
    __tablename__ = "recruitments"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="所属工作室ID")
    title = Column(String(200), nullable=False, comment="招新标题")
    description = Column(Text, comment="招新描述/要求")
    requirements = Column(Text, comment="报名要求")
    recruitment_count = Column(Integer, default=0, comment="计划招收人数")
    start_time = Column(DateTime, nullable=False, comment="报名开始时间")
    end_time = Column(DateTime, nullable=False, comment="报名结束时间")
    interview_time = Column(DateTime, comment="面试时间")
    status = Column(Enum("draft", "open", "closed", "interviewing", "completed"), default="draft",
                    nullable=False, comment="状态：草稿/开放报名/报名截止/面试中/已完成")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="recruitments")
    creator = relationship("User", foreign_keys=[created_by])
    applicants = relationship("RecruitmentApplicant", back_populates="recruitment", cascade="all, delete-orphan")


class RecruitmentApplicant(Base):
    """招新报名表"""
    __tablename__ = "recruitment_applicants"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    recruitment_id = Column(BigInteger, ForeignKey("recruitments.id", ondelete="CASCADE"), nullable=False, comment="招新ID")
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="申请人ID")
    name = Column(String(50), nullable=False, comment="申请人姓名")
    student_id = Column(String(20), nullable=False, comment="学号")
    major = Column(String(100), comment="专业")
    phone = Column(String(20), comment="联系方式")
    email = Column(String(100), comment="邮箱")
    self_introduction = Column(Text, comment="自我介绍/申请理由")
    experience = Column(Text, comment="相关经历")
    status = Column(Enum("pending", "interviewed", "accepted", "rejected"), default="pending",
                    nullable=False, comment="状态：待审核/已面试/已录取/已拒绝")
    interview_score = Column(Integer, comment="面试评分(0-100)")
    interview_feedback = Column(Text, comment="面试反馈")
    interview_result = Column(Text, comment="面试结果备注")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    recruitment = relationship("Recruitment", back_populates="applicants")
    user = relationship("User", foreign_keys=[user_id])