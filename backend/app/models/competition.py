"""
竞赛管理模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Competition(Base):
    """竞赛管理模型"""
    __tablename__ = "competitions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="所属工作室ID")
    name = Column(String(200), nullable=False, comment="竞赛名称")
    level = Column(Enum("school", "city", "provincial", "national", "international"), default="school",
                   nullable=False, comment="竞赛级别：校级/市级/省级/国家级/国际级")
    organizer = Column(String(200), comment="主办单位")
    registration_deadline = Column(DateTime, comment="报名截止时间")
    contest_time = Column(DateTime, comment="竞赛时间")
    description = Column(Text, comment="竞赛描述")
    requirements = Column(Text, comment="参赛要求")
    award_level = Column(Text, comment="获奖等级说明")
    status = Column(Enum("draft", "registration", "ongoing", "completed", "archived"), default="draft",
                    nullable=False, comment="状态：草稿/报名中/进行中/已结束/已归档")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="competitions")
    creator = relationship("User", foreign_keys=[created_by])
    teams = relationship("CompetitionTeam", back_populates="competition", cascade="all, delete-orphan")


class CompetitionTeam(Base):
    """竞赛团队模型"""
    __tablename__ = "competition_teams"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    competition_id = Column(BigInteger, ForeignKey("competitions.id", ondelete="CASCADE"), nullable=False, comment="竞赛ID")
    name = Column(String(100), nullable=False, comment="团队名称")
    leader_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="团队负责人ID")
    description = Column(Text, comment="团队介绍/分工")
    status = Column(Enum("pending", "approved", "rejected", "withdrawn"), default="pending",
                    nullable=False, comment="状态：待审核/已通过/已拒绝/已退出")
    award_result = Column(String(100), comment="获奖结果")
    final_score = Column(Integer, comment="最终得分")
    rank = Column(Integer, comment="排名")
    project_id = Column(BigInteger, ForeignKey("projects.id"), comment="关联项目ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    competition = relationship("Competition", back_populates="teams")
    leader = relationship("User", foreign_keys=[leader_id])
    project = relationship("Project")
    members = relationship("CompetitionTeamMember", back_populates="team", cascade="all, delete-orphan")
    progress_reports = relationship("CompetitionProgress", back_populates="team", cascade="all, delete-orphan")


class CompetitionTeamMember(Base):
    """竞赛团队成员模型"""
    __tablename__ = "competition_team_members"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    team_id = Column(BigInteger, ForeignKey("competition_teams.id", ondelete="CASCADE"), nullable=False, comment="团队ID")
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="成员ID")
    role = Column(String(50), comment="职责/分工")
    joined_at = Column(DateTime, server_default=func.now(), nullable=False)

    # 关联
    team = relationship("CompetitionTeam", back_populates="members")
    user = relationship("User", foreign_keys=[user_id])


class CompetitionProgress(Base):
    """竞赛进度报告模型"""
    __tablename__ = "competition_progress"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    team_id = Column(BigInteger, ForeignKey("competition_teams.id", ondelete="CASCADE"), nullable=False, comment="团队ID")
    title = Column(String(200), nullable=False, comment="进度标题")
    content = Column(Text, nullable=False, comment="进度内容")
    progress = Column(Integer, default=0, nullable=False, comment="完成进度百分比(0-100)")
    attachments = Column(Text, comment="附件JSON数组")
    submit_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="提交人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    team = relationship("CompetitionTeam", back_populates="progress_reports")
    submitter = relationship("User", foreign_keys=[submit_by])