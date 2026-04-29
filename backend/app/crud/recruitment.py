"""
招新管理CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from app.models.recruitment import Recruitment, RecruitmentApplicant
from app.models.user import User


class RecruitmentCRUD:
    """招新CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, recruitment_id: int) -> Optional[Recruitment]:
        return db.query(Recruitment).filter(Recruitment.id == recruitment_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 10, studio_id: Optional[int] = None,
                 status: Optional[str] = None, role_filter: Optional[str] = None) -> Tuple[List, int]:
        """获取招新列表"""
        query = db.query(Recruitment)

        if studio_id:
            query = query.filter(Recruitment.studio_id == studio_id)
        if status:
            query = query.filter(Recruitment.status == status)
        elif role_filter:
            query = query.filter(Recruitment.status == role_filter)

        total = query.count()
        items = query.order_by(desc(Recruitment.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create(db: Session, request, user_id: int) -> Recruitment:
        """创建招新"""
        recruitment = Recruitment(
            studio_id=request.studio_id,
            title=request.title,
            description=request.description,
            requirements=request.requirements,
            recruitment_count=request.recruitment_count,
            start_time=request.start_time,
            end_time=request.end_time,
            interview_time=request.interview_time,
            status="draft",
            created_by=user_id
        )
        db.add(recruitment)
        db.commit()
        db.refresh(recruitment)
        return recruitment

    @staticmethod
    def update(db: Session, recruitment_id: int, request) -> Optional[Recruitment]:
        """更新招新"""
        recruitment = db.query(Recruitment).filter(Recruitment.id == recruitment_id).first()
        if not recruitment:
            return None

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(recruitment, key):
                setattr(recruitment, key, value)

        db.commit()
        db.refresh(recruitment)
        return recruitment

    @staticmethod
    def delete(db: Session, recruitment_id: int) -> bool:
        """删除招新"""
        recruitment = db.query(Recruitment).filter(Recruitment.id == recruitment_id).first()
        if not recruitment:
            return False
        db.delete(recruitment)
        db.commit()
        return True

    # 报名管理
    @staticmethod
    def get_applicant_list(db: Session, recruitment_id: int, status: Optional[str] = None,
                           page: int = 1, size: int = 10) -> Tuple[List, int]:
        """获取报名列表"""
        query = db.query(RecruitmentApplicant).filter(RecruitmentApplicant.recruitment_id == recruitment_id)
        if status:
            query = query.filter(RecruitmentApplicant.status == status)

        total = query.count()
        items = query.order_by(desc(RecruitmentApplicant.created_at)).offset((page - 1) * size).limit(size).all()

        result = []
        for item in items:
            result.append({
                "id": item.id,
                "recruitment_id": item.recruitment_id,
                "user_id": item.user_id,
                "name": item.name,
                "student_id": item.student_id,
                "major": item.major,
                "phone": item.phone,
                "email": item.email,
                "self_introduction": item.self_introduction,
                "experience": item.experience,
                "status": item.status,
                "interview_score": item.interview_score,
                "interview_feedback": item.interview_feedback,
                "interview_result": item.interview_result,
                "created_at": item.created_at
            })

        return result, total

    @staticmethod
    def create_applicant(db: Session, request, user: User) -> RecruitmentApplicant:
        """创建报名"""
        applicant = RecruitmentApplicant(
            recruitment_id=request.recruitment_id,
            user_id=user.id,
            name=user.name,
            student_id=user.student_id,
            major=user.major,
            phone=user.phone,
            email=user.email,
            self_introduction=request.self_introduction,
            experience=request.experience,
            status="pending"
        )
        db.add(applicant)
        db.commit()
        db.refresh(applicant)
        return applicant

    @staticmethod
    def update_applicant(db: Session, applicant_id: int, request) -> bool:
        """更新报名状态"""
        applicant = db.query(RecruitmentApplicant).filter(RecruitmentApplicant.id == applicant_id).first()
        if not applicant:
            return False

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(applicant, key):
                setattr(applicant, key, value)

        db.commit()
        return True

    @staticmethod
    def get_my_applications(db: Session, user_id: int, page: int = 1, size: int = 10) -> Tuple[List, int]:
        """获取我的报名记录"""
        query = db.query(RecruitmentApplicant).filter(RecruitmentApplicant.user_id == user_id)
        total = query.count()
        items = query.order_by(desc(RecruitmentApplicant.created_at)).offset((page - 1) * size).limit(size).all()

        result = []
        for item in items:
            recruitment = db.query(Recruitment).filter(Recruitment.id == item.recruitment_id).first()
            result.append({
                "id": item.id,
                "recruitment_id": item.recruitment_id,
                "recruitment_title": recruitment.title if recruitment else "",
                "studio_name": recruitment.studio.name if recruitment and recruitment.studio else "",
                "name": item.name,
                "status": item.status,
                "created_at": item.created_at
            })

        return result, total


recruitment_crud = RecruitmentCRUD()