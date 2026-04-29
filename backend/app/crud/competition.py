"""
竞赛管理CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.competition import Competition, CompetitionTeam, CompetitionTeamMember, CompetitionProgress


class CompetitionCRUD:
    """竞赛CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, competition_id: int) -> Optional[Competition]:
        return db.query(Competition).filter(Competition.id == competition_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 10, studio_id: Optional[int] = None,
                 level: Optional[str] = None, status: Optional[str] = None) -> Tuple[List, int]:
        """获取竞赛列表"""
        query = db.query(Competition)

        if studio_id:
            query = query.filter(Competition.studio_id == studio_id)
        if level:
            query = query.filter(Competition.level == level)
        if status:
            query = query.filter(Competition.status == status)

        total = query.count()
        items = query.order_by(desc(Competition.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create(db: Session, request, user_id: int) -> Competition:
        """创建竞赛"""
        competition = Competition(
            studio_id=request.studio_id,
            name=request.name,
            level=request.level,
            organizer=request.organizer,
            registration_deadline=request.registration_deadline,
            contest_time=request.contest_time,
            description=request.description,
            requirements=request.requirements,
            award_level=request.award_level,
            status="draft",
            created_by=user_id
        )
        db.add(competition)
        db.commit()
        db.refresh(competition)
        return competition

    @staticmethod
    def update(db: Session, competition_id: int, request) -> Optional[Competition]:
        """更新竞赛"""
        competition = db.query(Competition).filter(Competition.id == competition_id).first()
        if not competition:
            return None

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(competition, key):
                setattr(competition, key, value)

        db.commit()
        db.refresh(competition)
        return competition

    @staticmethod
    def delete(db: Session, competition_id: int) -> bool:
        """删除竞赛"""
        competition = db.query(Competition).filter(Competition.id == competition_id).first()
        if not competition:
            return False
        db.delete(competition)
        db.commit()
        return True

    # 团队管理
    @staticmethod
    def get_teams_by_competition(db: Session, competition_id: int) -> List[CompetitionTeam]:
        """获取竞赛团队列表"""
        return db.query(CompetitionTeam).filter(CompetitionTeam.competition_id == competition_id).all()

    @staticmethod
    def create_team(db: Session, request, user_id: int) -> CompetitionTeam:
        """创建团队"""
        team = CompetitionTeam(
            competition_id=request.competition_id,
            name=request.name,
            leader_id=user_id,
            description=request.description,
            status="pending"
        )
        db.add(team)
        db.commit()
        db.refresh(team)

        # 添加团队成员
        if request.member_ids:
            for member_id in request.member_ids:
                member = CompetitionTeamMember(
                    team_id=team.id,
                    user_id=member_id
                )
                db.add(member)
            db.commit()
            db.refresh(team)

        return team

    @staticmethod
    def update_team(db: Session, team_id: int, request, user_id: int, role: str) -> bool:
        """更新团队"""
        team = db.query(CompetitionTeam).filter(CompetitionTeam.id == team_id).first()
        if not team:
            return False

        # 检查权限
        if role != "admin" and role != "teacher" and team.leader_id != user_id:
            return False

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(team, key):
                setattr(team, key, value)

        db.commit()
        return True

    @staticmethod
    def delete_team(db: Session, team_id: int) -> bool:
        """删除团队"""
        team = db.query(CompetitionTeam).filter(CompetitionTeam.id == team_id).first()
        if not team:
            return False
        db.delete(team)
        db.commit()
        return True

    # 进度管理
    @staticmethod
    def get_progress_list(db: Session, team_id: int) -> List[CompetitionProgress]:
        """获取进度列表"""
        return db.query(CompetitionProgress).filter(CompetitionProgress.team_id == team_id).order_by(desc(CompetitionProgress.created_at)).all()

    @staticmethod
    def create_progress(db: Session, request, user_id: int) -> CompetitionProgress:
        """创建进度"""
        progress = CompetitionProgress(
            team_id=request.team_id,
            title=request.title,
            content=request.content,
            progress=request.progress,
            attachments=request.attachments,
            submit_by=user_id
        )
        db.add(progress)
        db.commit()
        db.refresh(progress)
        return progress

    @staticmethod
    def update_progress(db: Session, progress_id: int, request, user_id: int, role: str) -> bool:
        """更新进度"""
        progress = db.query(CompetitionProgress).filter(CompetitionProgress.id == progress_id).first()
        if not progress:
            return False

        # 检查权限（提交者或教师或管理员）
        team = db.query(CompetitionTeam).filter(CompetitionTeam.id == progress.team_id).first()
        if role != "admin" and role != "teacher" and progress.submit_by != user_id and (not team or team.leader_id != user_id):
            return False

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(progress, key):
                setattr(progress, key, value)

        db.commit()
        return True


competition_crud = CompetitionCRUD()