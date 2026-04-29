"""
工作室成员CRUD操作
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.studio_member import StudioMember
from app.models.studio import Studio
from app.models.user import User


class StudioMemberCRUD:
    """工作室成员CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, member_id: int) -> Optional[StudioMember]:
        """根据ID获取成员记录"""
        return db.query(StudioMember).filter(StudioMember.id == member_id).first()

    @staticmethod
    def get_by_studio_and_student(db: Session, studio_id: int,
                                   student_id: str) -> Optional[StudioMember]:
        """根据工作室ID和学号获取成员记录"""
        return db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.student_id == student_id
        ).first()

    @staticmethod
    def check_pending_or_approved(db: Session, studio_id: int,
                                   student_id: str) -> bool:
        """检查是否存在待审核或已通过的申请"""
        member = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.student_id == student_id,
            StudioMember.status.in_(["pending", "approved"])
        ).first()
        return member is not None

    @staticmethod
    def is_member(db: Session, studio_id: int, student_id: str) -> bool:
        """检查用户是否是工作室成员（已通过审核）"""
        member = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.student_id == student_id,
            StudioMember.status == "approved"
        ).first()
        return member is not None

    @staticmethod
    def check_pending_by_user(db: Session, studio_id: int,
                               student_id: str) -> bool:
        """检查用户是否有待审核的申请"""
        member = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.student_id == student_id,
            StudioMember.status == "pending"
        ).first()
        return member is not None

    @staticmethod
    def create_pending(db: Session, studio_id: int, student_id: str,
                       name: str, apply_reason: Optional[str] = None,
                       user_id: Optional[int] = None) -> StudioMember:
        """创建待审核的申请"""
        member = StudioMember(
            studio_id=studio_id,
            user_id=user_id,
            student_id=student_id,
            name=name,
            apply_reason=apply_reason,
            status="pending"
        )
        db.add(member)
        db.commit()
        db.refresh(member)
        return member

    @staticmethod
    def get_applications(
        db: Session,
        user_id: int,
        user_role: str,
        page: int = 1,
        size: int = 10,
        status: Optional[str] = None
    ) -> tuple:
        """获取申请列表（根据角色返回不同数据）"""
        # 管理员可以看到所有申请
        if user_role == "admin":
            query = db.query(StudioMember)
        elif user_role == "teacher":
            # 教师只能看到自己工作室的申请
            teacher_studios = db.query(Studio).filter(
                Studio.teacher_id == user_id
            ).all()
            studio_ids = [s.id for s in teacher_studios]
            if not studio_ids:
                return [], 0
            query = db.query(StudioMember).filter(
                StudioMember.studio_id.in_(studio_ids)
            )
        else:
            # 学生只能看到自己的申请
            user = db.query(User).filter(User.id == user_id).first()
            if not user or not user.student_id:
                return [], 0
            query = db.query(StudioMember).filter(
                StudioMember.student_id == user.student_id
            )

        if status:
            query = query.filter(StudioMember.status == status)

        total = query.count()
        items = query.order_by(StudioMember.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        # 填充工作室名称
        result = []
        for item in items:
            studio = db.query(Studio).filter(Studio.id == item.studio_id).first()
            result.append({
                "id": item.id,
                "studio_id": item.studio_id,
                "studio_name": studio.name if studio else "",
                "student_id": item.student_id,
                "name": item.name,
                "apply_reason": item.apply_reason,
                "status": item.status,
                "reject_reason": item.reject_reason,
                "reviewed_at": item.reviewed_at,
                "created_at": item.created_at
            })

        return result, total

    @staticmethod
    def get_pending_applications(
        db: Session,
        page: int = 1,
        size: int = 10
    ) -> tuple:
        """获取所有待审核的申请（仅限pending状态）"""
        query = db.query(StudioMember).filter(
            StudioMember.status == "pending"
        )

        total = query.count()
        items = query.order_by(StudioMember.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        # 填充工作室名称
        result = []
        for item in items:
            studio = db.query(Studio).filter(Studio.id == item.studio_id).first()
            result.append({
                "id": item.id,
                "studio_id": item.studio_id,
                "studio_name": studio.name if studio else "",
                "student_id": item.student_id,
                "name": item.name,
                "apply_reason": item.apply_reason,
                "status": item.status,
                "reject_reason": item.reject_reason,
                "reviewed_at": item.reviewed_at,
                "created_at": item.created_at
            })

        return result, total

    @staticmethod
    def review(db: Session, member: StudioMember, action: str,
               reviewer_id: int, reject_reason: Optional[str] = None) -> StudioMember:
        """审核申请"""
        member.reviewed_by = reviewer_id
        member.reviewed_at = datetime.now()

        if action == "approve":
            member.status = "approved"
            member.reject_reason = None
        else:
            member.status = "rejected"
            member.reject_reason = reject_reason

        db.commit()
        db.refresh(member)
        return member

    @staticmethod
    def get_studio_members(
        db: Session,
        studio_id: int,
        page: int = 1,
        size: int = 10
    ) -> tuple:
        """获取工作室成员列表"""
        query = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.status == "approved"
        )

        total = query.count()
        items = query.order_by(StudioMember.reviewed_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return items, total


studio_member_crud = StudioMemberCRUD()
