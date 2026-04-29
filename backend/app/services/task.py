"""
任务服务
"""
from typing import Optional, Tuple, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.schemas.task import TaskCreate, TaskUpdate, MyTaskItem
from app.crud import task_crud, project_crud, studio_crud


class TaskService:
    """任务服务类"""

    @staticmethod
    def check_permission(db: Session, project_id: int, user: User) -> Tuple[bool, str]:
        """
        检查用户是否有权限操作该项目
        """
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return False, "项目不存在"

        if user.role == "admin":
            return True, ""

        if user.role == "teacher":
            studio = studio_crud.get_by_id(db, project.studio_id)
            if studio and studio.teacher_id == user.id:
                return True, ""
            return False, "无权操作此项目"

        # 学生：必须是项目成员
        membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user.id
        ).first()

        if not membership:
            return False, "您不是项目成员，无权操作"

        return True, ""

    @staticmethod
    def is_project_leader(db: Session, project_id: int, user_id: int) -> bool:
        """检查用户是否是项目负责人"""
        project = db.query(Project).filter(Project.id == project_id).first()
        if project and project.leader_id == user_id:
            return True
        return False

    @staticmethod
    def create_task(db: Session, project_id: int,
                     request: TaskCreate,
                     creator: User) -> Tuple[Optional[dict], str]:
        """
        创建任务
        """
        # 权限检查
        has_perm, error = TaskService.check_permission(db, project_id, creator)
        if not has_perm:
            return None, error

        # 教师或项目负责人可以创建任务
        if creator.role == "student" and not TaskService.is_project_leader(db, project_id, creator.id):
            return None, "只有项目负责人可以创建任务"

        task = task_crud.create(
            db=db,
            project_id=project_id,
            title=request.title,
            description=request.description,
            assignee_id=request.assignee_id,
            priority=request.priority,
            due_date=request.due_date,
            created_by=creator.id
        )

        return task_crud.get_detail(db, task.id), ""

    @staticmethod
    def get_task_list(db: Session, user: User,
                       page: int = 1, size: int = 10,
                       project_id: Optional[int] = None,
                       assignee_id: Optional[int] = None,
                       status: Optional[str] = None) -> dict:
        """获取任务列表"""
        tasks, total = task_crud.get_list(
            db, page, size, project_id, assignee_id, status
        )

        items = []
        for t in tasks:
            from app.models.user import User
            assignee_name = None
            if t.assignee_id:
                assignee = db.query(User).filter(User.id == t.assignee_id).first()
                assignee_name = assignee.name if assignee else None

            creator = db.query(User).filter(User.id == t.created_by).first()

            items.append({
                "id": t.id,
                "project_id": t.project_id,
                "title": t.title,
                "description": t.description,
                "assignee_id": t.assignee_id,
                "assignee_name": assignee_name,
                "priority": t.priority,
                "status": t.status,
                "due_date": t.due_date,
                "completed_at": t.completed_at,
                "created_by": t.created_by,
                "created_by_name": creator.name if creator else "",
                "created_at": t.created_at,
                "updated_at": t.updated_at
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size
        }

    @staticmethod
    def get_my_tasks(db: Session, user: User,
                     page: int = 1, size: int = 10) -> dict:
        """获取我的任务"""
        tasks, total = task_crud.get_my_tasks(db, user.id, page, size)

        items = []
        for t in tasks:
            project = db.query(Project).filter(Project.id == t.project_id).first()
            studio_name = ""
            if project and project.studio_id:
                # 直接查询 studio，避免懒加载问题
                from app.models.studio import Studio
                studio = db.query(Studio).filter(Studio.id == project.studio_id).first()
                studio_name = studio.name if studio else ""
            
            items.append({
                "id": t.id,
                "project_id": t.project_id,
                "project_name": project.name if project else "",
                "studio_name": studio_name,
                "title": t.title,
                "priority": t.priority,
                "status": t.status,
                "due_date": t.due_date
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "size": size
        }

    @staticmethod
    def update_task_status(db: Session, task_id: int,
                            status: str, user: User) -> Tuple[Optional[dict], str]:
        """
        更新任务状态（学生只能更新自己被指派的任务）
        """
        task = task_crud.get_by_id(db, task_id)
        if not task:
            return None, "任务不存在"

        # 学生只能更新自己的任务
        if user.role == "student":
            if task.assignee_id != user.id:
                return None, "只能更新自己被指派的任务"

        # 更新状态
        task = task_crud.update_status(db, task, status)

        return task_crud.get_detail(db, task.id), ""

    @staticmethod
    def get_task_detail(db: Session, task_id: int,
                         user: User) -> Tuple[Optional[dict], str]:
        """获取任务详情"""
        detail = task_crud.get_detail(db, task_id)
        if not detail:
            return None, "任务不存在"

        # 权限检查
        if user.role == "student":
            membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == detail["project_id"],
                ProjectMember.user_id == user.id
            ).first()
            if not membership:
                return None, "无权访问此任务"

        return detail, ""

    @staticmethod
    def update_task(db: Session, task_id: int,
                   request: TaskUpdate,
                   user: User) -> Tuple[Optional[dict], str]:
        """
        修改任务
        - 管理员/教师/项目负责人可修改
        """
        task = task_crud.get_by_id(db, task_id)
        if not task:
            return None, "任务不存在"

        # 权限检查
        project = db.query(Project).filter(Project.id == task.project_id).first()
        if not project:
            return None, "项目不存在"

        if user.role == "student" and project.leader_id != user.id:
            return None, "无权修改此任务"

        if user.role == "teacher":
            studio = studio_crud.get_by_id(db, project.studio_id)
            if not studio or studio.teacher_id != user.id:
                return None, "无权修改此任务"

        # 更新任务
        update_data = request.model_dump(exclude_unset=True)
        task = task_crud.update(db, task, **update_data)

        return task_crud.get_detail(db, task.id), ""

    @staticmethod
    def delete_task(db: Session, task_id: int,
                    user: User) -> Tuple[bool, str]:
        """
        删除任务
        - 管理员/教师/项目负责人可删除
        """
        task = task_crud.get_by_id(db, task_id)
        if not task:
            return False, "任务不存在"

        # 权限检查
        project = db.query(Project).filter(Project.id == task.project_id).first()
        if not project:
            return False, "项目不存在"

        if user.role == "student" and project.leader_id != user.id:
            return False, "无权删除此任务"

        if user.role == "teacher":
            studio = studio_crud.get_by_id(db, project.studio_id)
            if not studio or studio.teacher_id != user.id:
                return False, "无权删除此任务"

        task_crud.delete(db, task_id)
        return True, ""


task_service = TaskService()
