"""
工作室服务
"""
from typing import Optional, Tuple, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.studio import Studio
from app.models.studio_member import StudioMember
from app.schemas.studio import (
    StudioApplyRequest, StudioDetail, StudioListItem,
    MyStudioItem, ApplicationItem
)
from app.crud import studio_crud, studio_member_crud
from app.services.auth import auth_service


class StudioService:
    """工作室服务类"""

    @staticmethod
    def apply_studio(db: Session, studio_id: int,
                     request: StudioApplyRequest) -> Tuple[bool, str]:
        """
        游客申请加入工作室
        返回: (是否成功, 错误信息)
        """
        # 检查工作室是否存在
        studio = studio_crud.get_by_id(db, studio_id)
        if not studio:
            return False, "工作室不存在"

        if studio.status != "active":
            return False, "工作室已停用"

        # 检查是否有待审核或已通过的申请
        if studio_member_crud.check_pending_or_approved(db, studio_id, request.student_id):
            return False, "您已申请过该工作室，请勿重复申请"

        # 创建申请
        studio_member_crud.create_pending(
            db=db,
            studio_id=studio_id,
            student_id=request.student_id,
            name=request.name,
            apply_reason=request.apply_reason
        )

        return True, ""

    @staticmethod
    def apply_studio_loggedin(db: Session, studio_id: int,
                               user: User,
                               apply_reason: Optional[str] = None) -> Tuple[bool, str]:
        """
        已登录用户申请加入工作室
        返回: (是否成功, 错误信息)
        """
        # 检查工作室是否存在
        studio = studio_crud.get_by_id(db, studio_id)
        if not studio:
            return False, "工作室不存在"

        if studio.status != "active":
            return False, "工作室已停用"

        # 检查是否已经是成员
        if studio_member_crud.is_member(db, studio_id, user.id):
            return False, "您已是该工作室成员"

        # 检查是否有待审核的申请
        if studio_member_crud.check_pending_by_user(db, studio_id, user.id):
            return False, "您已有待审核的申请，请勿重复申请"

        # 创建申请（使用已登录用户的信息）
        studio_member_crud.create_pending(
            db=db,
            studio_id=studio_id,
            user_id=user.id,
            student_id=user.student_id,
            name=user.name,
            apply_reason=apply_reason
        )

        return True, ""

    @staticmethod
    def review_application(db: Session, member_id: int,
                          reviewer: User, action: str,
                          reject_reason: Optional[str] = None) -> Tuple[bool, str]:
        """
        审核申请
        返回: (是否成功, 错误信息)
        """
        # 获取申请记录
        member = studio_member_crud.get_by_id(db, member_id)
        if not member:
            return False, "申请记录不存在"

        # 检查权限（是否是该工作室的负责人）
        studio = studio_crud.get_by_id(db, member.studio_id)
        if not studio or studio.teacher_id != reviewer.id:
            if reviewer.role != "admin":
                return False, "无权审核此申请"

        if action not in ["approve", "reject"]:
            return False, "无效的操作"

        if action == "reject" and not reject_reason:
            return False, "请填写拒绝原因"

        # 审核
        member = studio_member_crud.review(
            db=db,
            member=member,
            action=action,
            reviewer_id=reviewer.id,
            reject_reason=reject_reason
        )

        # 如果是批准，动态建号
        if action == "approve":
            user = auth_service.create_user_from_student_id(
                db=db,
                student_id=member.student_id,
                name=member.name
            )
            # 更新申请的user_id
            member.user_id = user.id
            db.commit()

        return True, ""

    @staticmethod
    def get_studio_list(db: Session, page: int = 1, size: int = 10,
                        keyword: Optional[str] = None,
                        major: Optional[str] = None) -> dict:
        """获取工作室列表"""
        items, total = studio_crud.get_list(
            db, page, size, keyword, major
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size
        }

    @staticmethod
    def get_studio_detail(db: Session, studio_id: int) -> Optional[dict]:
        """获取工作室详情"""
        return studio_crud.get_detail(db, studio_id)

    @staticmethod
    def get_my_studios(db: Session, user: User) -> List[MyStudioItem]:
        """获取我的工作室列表"""
        return studio_crud.get_my_studios(db, user.id, user.role)

    @staticmethod
    def get_applications(db: Session, user: User,
                         page: int = 1, size: int = 10,
                         status: Optional[str] = None) -> dict:
        """获取申请列表（根据用户角色返回不同数据）"""
        items, total = studio_member_crud.get_applications(
            db, user.id, user.role, page, size, status
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size
        }



    @staticmethod
    def get_studio_members(db: Session, studio_id: int,
                           page: int = 1, size: int = 10) -> tuple:
        """获取工作室成员列表"""
        return studio_member_crud.get_studio_members(db, studio_id, page, size)


studio_service = StudioService()
