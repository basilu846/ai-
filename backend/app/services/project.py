"""
项目服务
"""
from typing import Optional, Tuple, List
from datetime import date
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.project import Project
from app.models.studio_member import StudioMember
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectDetail
from app.crud import project_crud, studio_crud


class ProjectService:
    """项目服务类"""

    @staticmethod
    def validate_members(db: Session, studio_id: int, leader_id: int,
                         member_ids: List[int]) -> Tuple[bool, str]:
        """
        验证项目成员是否都是工作室成员
        返回: (是否有效, 错误信息)
        """
        all_member_ids = list(set(member_ids + [leader_id]))

        for mid in all_member_ids:
            # 检查是否是工作室已审核通过的成员
            membership = db.query(StudioMember).filter(
                StudioMember.studio_id == studio_id,
                StudioMember.user_id == mid,
                StudioMember.status == "approved"
            ).first()

            if not membership:
                return False, f"用户ID {mid} 不是该工作室的成员"

        return True, ""

    @staticmethod
    def create_project(db: Session, request: ProjectCreate,
                        creator: User) -> Tuple[Optional[Project], str]:
        """
        创建项目
        返回: (项目, 错误信息)
        """
        # 验证工作室
        studio = studio_crud.get_by_id(db, request.studio_id)
        if not studio:
            return None, "工作室不存在"

        # 验证权限（教师或管理员）
        if creator.role == "student":
            return None, "学生无权创建项目"

        if creator.role == "teacher" and studio.teacher_id != creator.id:
            return None, "只能在自己的工作室创建项目"

        # 验证成员
        valid, error = ProjectService.validate_members(
            db, request.studio_id, request.leader_id, request.member_ids
        )
        if not valid:
            return None, error

        project = project_crud.create(
            db=db,
            studio_id=request.studio_id,
            name=request.name,
            type=request.type,
            leader_id=request.leader_id,
            created_by=creator.id,
            member_ids=request.member_ids,
            start_date=request.start_date,
            end_date=request.end_date,
            description=request.description
        )

        return project, ""

    @staticmethod
    def get_project_list(db: Session, user: User,
                          page: int = 1, size: int = 10,
                          studio_id: Optional[int] = None,
                          status: Optional[str] = None) -> dict:
        """获取项目列表"""
        items, total = project_crud.get_list(
            db, page, size, studio_id, status,
            user_id=user.id, user_role=user.role
        )
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size
        }

    @staticmethod
    def get_project_detail(db: Session, project_id: int,
                            user: User) -> Tuple[Optional[dict], str]:
        """
        获取项目详情
        返回: (项目详情, 错误信息)
        """
        detail = project_crud.get_detail(db, project_id)
        if not detail:
            return None, "项目不存在"

        # 权限检查
        if user.role == "student":
            from app.models.project_member import ProjectMember
            membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user.id
            ).first()
            if not membership:
                return None, "无权访问此项目"
        elif user.role == "teacher":
            studio = studio_crud.get_by_id(db, detail["studio_id"])
            if studio and studio.teacher_id != user.id:
                return None, "无权访问此项目"

        return detail, ""

    @staticmethod
    def update_project(db: Session, project_id: int,
                       request: ProjectUpdate,
                       user: User) -> Tuple[Optional[dict], str]:
        """
        更新项目
        返回: (项目, 错误信息)
        """
        project = project_crud.get_by_id(db, project_id)
        if not project:
            return None, "项目不存在"

        # 权限检查
        studio = studio_crud.get_by_id(db, project.studio_id)

        # 管理员可以编辑任何项目
        if user.role == "admin":
            pass
        # 教师：如果是该项目的指导老师（工作室负责人）或工作室成员老师，可以编辑
        elif user.role == "teacher":
            is_teacher = False
            if studio and studio.teacher_id == user.id:
                is_teacher = True
            else:
                # 检查是否是工作室成员老师
                member = db.query(StudioMember).filter(
                    StudioMember.studio_id == project.studio_id,
                    StudioMember.user_id == user.id,
                    StudioMember.status == "approved"
                ).first()
                if member:
                    is_teacher = True
            if not is_teacher:
                return None, "无权修改此项目"
        # 学生：如果是项目负责人，可以编辑
        elif user.role == "student" and project.leader_id == user.id:
            pass
        else:
            return None, "无权修改此项目"

        # 更新
        update_data = request.model_dump(exclude_unset=True)
        project = project_crud.update(db, project, **update_data)

        return project_crud.get_detail(db, project.id), ""

    @staticmethod
    def update_project_status(db: Session, project_id: int,
                               status: str, user: User) -> Tuple[bool, str]:
        """
        更新项目状态
        """
        project = project_crud.get_by_id(db, project_id)
        if not project:
            return False, "项目不存在"

        # 权限检查
        studio = studio_crud.get_by_id(db, project.studio_id)
        if user.role == "teacher":
            is_teacher = False
            if studio and studio.teacher_id == user.id:
                is_teacher = True
            else:
                # 检查是否是工作室成员老师
                member = db.query(StudioMember).filter(
                    StudioMember.studio_id == project.studio_id,
                    StudioMember.user_id == user.id,
                    StudioMember.status == "approved"
                ).first()
                if member:
                    is_teacher = True
            if not is_teacher:
                return False, "无权操作"
        elif user.role == "admin":
            pass
        elif project.leader_id != user.id:
            return False, "无权操作"

        if status == "done":
            project.actual_end_date = date.today()

        project_crud.update(db, project, status=status)
        return True, ""


project_service = ProjectService()
