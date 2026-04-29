"""
任务CRUD操作
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import case
from app.models.task import Task
from app.models.project import Project


class TaskCRUD:
    """任务CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> Optional[Task]:
        """根据ID获取任务"""
        return db.query(Task).filter(Task.id == task_id).first()

    @staticmethod
    def get_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        project_id: Optional[int] = None,
        assignee_id: Optional[int] = None,
        status: Optional[str] = None
    ) -> tuple:
        """获取任务列表"""
        query = db.query(Task)

        if project_id:
            query = query.filter(Task.project_id == project_id)

        if assignee_id:
            query = query.filter(Task.assignee_id == assignee_id)

        if status:
            query = query.filter(Task.status == status)

        total = query.count()
        tasks = query.order_by(Task.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return tasks, total

    @staticmethod
    def get_my_tasks(db: Session, user_id: int,
                     page: int = 1, size: int = 10) -> tuple:
        """获取我的任务"""
        query = db.query(Task).filter(Task.assignee_id == user_id)

        total = query.count()
        # 使用 case 实现 nullslast 兼容 SQLite
        tasks = query.order_by(
            case((Task.due_date.is_(None), 1), else_=0),
            Task.due_date.asc()
        ) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return tasks, total

    @staticmethod
    def create(db: Session, project_id: int, title: str,
               created_by: int, description: Optional[str] = None,
               assignee_id: Optional[int] = None,
               priority: str = "medium",
               due_date=None) -> Task:
        """创建任务"""
        task = Task(
            project_id=project_id,
            title=title,
            description=description,
            assignee_id=assignee_id,
            priority=priority,
            due_date=due_date,
            created_by=created_by,
            status="pending"
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def update(db: Session, task: Task, **kwargs) -> Task:
        """更新任务"""
        for key, value in kwargs.items():
            if value is not None and hasattr(task, key):
                setattr(task, key, value)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def update_status(db: Session, task: Task, status: str) -> Task:
        """更新任务状态"""
        task.status = status
        task.updated_at = datetime.now()

        if status == "done":
            task.completed_at = datetime.now()

        db.commit()
        db.refresh(task)

        # 重新计算项目进度
        from app.crud.project import project_crud
        project_crud.update_progress(db, task.project_id)

        return task

    @staticmethod
    def get_detail(db: Session, task_id: int) -> Optional[dict]:
        """获取任务详情"""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return None

        project = db.query(Project).filter(Project.id == task.project_id).first()

        from app.models.user import User
        assignee_name = None
        if task.assignee_id:
            assignee = db.query(User).filter(User.id == task.assignee_id).first()
            assignee_name = assignee.name if assignee else None

        creator = db.query(User).filter(User.id == task.created_by).first()

        # 获取 studio 名称
        studio_name = ""
        studio_id = None
        if project and project.studio_id:
            studio_id = project.studio_id
            # 直接查询 studio 避免懒加载问题
            from app.models.studio import Studio
            studio = db.query(Studio).filter(Studio.id == project.studio_id).first()
            studio_name = studio.name if studio else ""

        return {
            "id": task.id,
            "project_id": task.project_id,
            "project_name": project.name if project else "",
            "studio_id": studio_id,
            "studio_name": studio_name,
            "title": task.title,
            "description": task.description,
            "assignee_id": task.assignee_id,
            "assignee_name": assignee_name,
            "priority": task.priority,
            "status": task.status,
            "due_date": task.due_date,
            "completed_at": task.completed_at,
            "created_by": task.created_by,
            "created_by_name": creator.name if creator else "",
            "created_at": task.created_at,
            "updated_at": task.updated_at
        }

    @staticmethod
    def delete(db: Session, task_id: int) -> bool:
        """删除任务"""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return False
        db.delete(task)
        db.commit()
        return True


task_crud = TaskCRUD()
