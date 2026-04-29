"""
项目CRUD操作
"""
from typing import Optional, List
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.studio import Studio
from app.models.studio_member import StudioMember


class ProjectCRUD:
    """项目CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Optional[Project]:
        """根据ID获取项目"""
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def get_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        studio_id: Optional[int] = None,
        status: Optional[str] = None,
        user_id: Optional[int] = None,
        user_role: Optional[str] = None
    ) -> tuple:
        """获取项目列表"""
        query = db.query(Project)

        # 权限过滤
        if user_role == "student" and user_id:
            # 学生只能看自己参与的项目
            project_ids = db.query(ProjectMember.project_id).filter(
                ProjectMember.user_id == user_id
            ).subquery()
            query = query.filter(Project.id.in_(project_ids))
        elif user_role == "teacher" and user_id:
            # 教师只能看自己工作室的项目
            studio_ids = db.query(Studio.id).filter(
                Studio.teacher_id == user_id
            ).subquery()
            query = query.filter(Project.studio_id.in_(studio_ids))

        if studio_id:
            query = query.filter(Project.studio_id == studio_id)

        if status:
            query = query.filter(Project.status == status)

        total = query.count()
        projects = query.order_by(Project.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        # 填充详情
        items = []
        for p in projects:
            # 安全获取 studio 信息，避免懒加载问题
            studio = None
            studio_name = ""
            teacher_id = None
            if p.studio_id:
                studio = db.query(Studio).filter(Studio.id == p.studio_id).first()
                if studio:
                    studio_name = studio.name
                    teacher_id = studio.teacher_id
            
            leader = db.query(ProjectMember).filter(
                ProjectMember.project_id == p.id,
                ProjectMember.role == "leader"
            ).first()
            leader_name = ""
            if leader:
                from app.models.user import User
                user = db.query(User).filter(User.id == leader.user_id).first()
                leader_name = user.name if user else ""

            member_count = db.query(ProjectMember).filter(
                ProjectMember.project_id == p.id
            ).count()

            from app.models.task import Task
            task_count = db.query(Task).filter(Task.project_id == p.id).count()

            items.append({
                "id": p.id,
                "studio_id": p.studio_id,
                "studio_name": studio_name,
                "teacher_id": teacher_id,
                "name": p.name,
                "type": p.type,
                "leader_id": p.leader_id,
                "leader_name": leader_name,
                "status": p.status,
                "progress": p.progress,
                "start_date": p.start_date,
                "end_date": p.end_date,
                "member_count": member_count,
                "task_count": task_count,
                "created_at": p.created_at
            })

        return items, total

    @staticmethod
    def get_detail(db: Session, project_id: int) -> Optional[dict]:
        """获取项目详情"""
        from app.models.user import User
        
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return None

        # 安全获取 studio 信息，避免懒加载问题
        studio = None
        studio_name = ""
        teacher_id = None
        if project.studio_id:
            studio = db.query(Studio).filter(Studio.id == project.studio_id).first()
            if studio:
                studio_name = studio.name
                teacher_id = studio.teacher_id

        creator = db.query(Project).filter(Project.id == project.id).first()
        leader_user = db.query(User).filter(User.id == project.leader_id).first()
        creator_user = db.query(User).filter(User.id == project.created_by).first()

        # 获取成员
        members = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id
        ).all()
        member_list = []
        for m in members:
            user = db.query(User).filter(User.id == m.user_id).first()
            if user:
                member_list.append({
                    "id": m.id,
                    "user_id": m.user_id,
                    "name": user.name,
                    "role": m.role,
                    "joined_at": m.joined_at
                })

        from app.models.task import Task
        task_count = db.query(Task).filter(Task.project_id == project_id).count()
        completed_count = db.query(Task).filter(
            Task.project_id == project_id,
            Task.status == "done"
        ).count()

        return {
            "id": project.id,
            "studio_id": project.studio_id,
            "studio_name": studio_name,
            "teacher_id": teacher_id,
            "name": project.name,
            "type": project.type,
            "leader_id": project.leader_id,
            "leader_name": leader_user.name if leader_user else "",
            "description": project.description,
            "status": project.status,
            "progress": project.progress,
            "start_date": project.start_date,
            "end_date": project.end_date,
            "actual_end_date": project.actual_end_date,
            "created_by": project.created_by,
            "created_by_name": creator_user.name if creator_user else "",
            "member_count": len(members),
            "task_count": task_count,
            "completed_task_count": completed_count,
            "members": member_list,
            "created_at": project.created_at,
            "updated_at": project.updated_at
        }

    @staticmethod
    def create(db: Session, studio_id: int, name: str, type: str,
               leader_id: int, created_by: int,
               member_ids: List[int],
               start_date: Optional[date] = None,
               end_date: Optional[date] = None,
               description: Optional[str] = None) -> Project:
        """创建项目"""
        project = Project(
            studio_id=studio_id,
            name=name,
            type=type,
            leader_id=leader_id,
            created_by=created_by,
            start_date=start_date,
            end_date=end_date,
            description=description,
            status="not_started",
            progress=0
        )
        db.add(project)
        db.flush()  # 获取project.id

        # 添加项目成员
        all_member_ids = list(set(member_ids + [leader_id]))
        for mid in all_member_ids:
            role = "leader" if mid == leader_id else "member"
            pm = ProjectMember(
                project_id=project.id,
                user_id=mid,
                role=role
            )
            db.add(pm)

        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def update(db: Session, project: Project, **kwargs) -> Project:
        """更新项目"""
        for key, value in kwargs.items():
            if value is not None and hasattr(project, key):
                setattr(project, key, value)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def update_progress(db: Session, project_id: int) -> int:
        """重新计算项目进度"""
        from app.models.task import Task
        total = db.query(Task).filter(Task.project_id == project_id).count()
        if total == 0:
            return 0

        completed = db.query(Task).filter(
            Task.project_id == project_id,
            Task.status == "done"
        ).count()

        progress = int((completed / total) * 100)
        db.query(Project).filter(Project.id == project_id).update(
            {"progress": progress}
        )
        db.commit()
        return progress

    @staticmethod
    def add_member(db: Session, project_id: int, user_id: int,
                   role: str = "member") -> ProjectMember:
        """添加项目成员"""
        pm = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            role=role
        )
        db.add(pm)
        db.commit()
        db.refresh(pm)
        return pm

    @staticmethod
    def remove_member(db: Session, project_id: int, user_id: int) -> bool:
        """移除项目成员"""
        pm = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id
        ).first()
        if pm:
            db.delete(pm)
            db.commit()
            return True
        return False

    @staticmethod
    def update_member_role(db: Session, project_id: int, user_id: int, role: str) -> bool:
        """修改项目成员角色"""
        pm = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id
        ).first()
        if not pm:
            return False
        pm.role = role
        db.commit()
        return True

    @staticmethod
    def delete(db: Session, project_id: int) -> bool:
        """删除项目"""
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return False
        db.delete(project)
        db.commit()
        return True


project_crud = ProjectCRUD()
