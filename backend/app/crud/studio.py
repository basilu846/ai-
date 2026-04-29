"""
工作室CRUD操作
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.studio import Studio
from app.models.studio_member import StudioMember
from app.models.user import User


class StudioCRUD:
    """工作室CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, studio_id: int) -> Optional[Studio]:
        """根据ID获取工作室"""
        return db.query(Studio).filter(Studio.id == studio_id).first()

    @staticmethod
    def get_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        keyword: Optional[str] = None,
        major: Optional[str] = None
    ) -> tuple:
        """获取工作室列表(带统计)"""
        query = db.query(
            Studio,
            func.count(StudioMember.id).label("member_count")
        ).outerjoin(
            StudioMember,
            (Studio.id == StudioMember.studio_id) & (StudioMember.status == "approved")
        ).filter(Studio.status == "active")

        if keyword:
            query = query.filter(Studio.name.contains(keyword))

        if major:
            query = query.filter(Studio.major == major)

        query = query.group_by(Studio.id)

        total = query.count()
        results = query.order_by(Studio.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        items = []
        for studio, member_count in results:
            # 安全获取 teacher_name
            teacher_name = ""
            if studio.teacher_id:
                teacher = db.query(User).filter(User.id == studio.teacher_id).first()
                teacher_name = teacher.name if teacher else ""
            item = {
                "id": studio.id,
                "name": studio.name,
                "major": studio.major,
                "teacher_name": teacher_name,
                "description": studio.description,
                "status": studio.status,
                "member_count": member_count
            }
            items.append(item)

        return items, total

    @staticmethod
    def get_studio_teacher_name(db: Session, teacher_id: int) -> str:
        """获取工作室负责人姓名"""
        teacher = db.query(User).filter(User.id == teacher_id).first()
        return teacher.name if teacher else ""

    @staticmethod
    def get_my_studios(db: Session, user_id: int, role: str = "student") -> List[dict]:
        """获取我的工作室列表"""
        if role == "teacher":
            # 教师：返回负责的工作室
            studios = db.query(Studio).filter(Studio.teacher_id == user_id).all()
            result = []
            for s in studios:
                # 安全获取 teacher_name
                teacher_name = ""
                if s.teacher_id:
                    teacher = db.query(User).filter(User.id == s.teacher_id).first()
                    teacher_name = teacher.name if teacher else ""
                result.append({
                    "id": s.id,
                    "name": s.name,
                    "major": s.major,
                    "teacher_name": teacher_name,
                    "role": "teacher",
                    "joined_at": None
                })
            return result
        else:
            # 学生：返回已加入的工作室
            memberships = db.query(StudioMember).filter(
                StudioMember.user_id == user_id,
                StudioMember.status == "approved"
            ).all()

            items = []
            for m in memberships:
                studio = db.query(Studio).filter(Studio.id == m.studio_id).first()
                if studio:
                    # 安全获取 teacher_name
                    teacher_name = ""
                    if studio.teacher_id:
                        teacher = db.query(User).filter(User.id == studio.teacher_id).first()
                        teacher_name = teacher.name if teacher else ""
                    items.append({
                        "id": studio.id,
                        "name": studio.name,
                        "major": studio.major,
                        "teacher_name": teacher_name,
                        "role": "member",
                        "joined_at": m.reviewed_at or m.created_at
                    })
            return items

    @staticmethod
    def create(db: Session, name: str, major: str, teacher_id: int,
               description: Optional[str] = None) -> Studio:
        """创建工作室"""
        studio = Studio(
            name=name,
            major=major,
            teacher_id=teacher_id,
            description=description
        )
        db.add(studio)
        db.commit()
        db.refresh(studio)
        return studio

    @staticmethod
    def update(db: Session, studio: Studio, **kwargs) -> Studio:
        """更新工作室"""
        for key, value in kwargs.items():
            if value is not None and hasattr(studio, key):
                setattr(studio, key, value)
        db.commit()
        db.refresh(studio)
        return studio

    @staticmethod
    def get_detail(db: Session, studio_id: int) -> Optional[dict]:
        """获取工作室详情"""
        from app.models.project import Project
        
        studio = db.query(Studio).filter(Studio.id == studio_id).first()
        if not studio:
            return None

        # 安全获取 teacher_name
        teacher_name = ""
        if studio.teacher_id:
            teacher = db.query(User).filter(User.id == studio.teacher_id).first()
            teacher_name = teacher.name if teacher else ""

        member_count = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.status == "approved"
        ).count()

        project_count = db.query(func.count()).select_from(
            Project
        ).filter(Project.studio_id == studio_id).scalar() or 0

        return {
            "id": studio.id,
            "name": studio.name,
            "major": studio.major,
            "teacher_id": studio.teacher_id,
            "teacher_name": teacher_name,
            "description": studio.description,
            "status": studio.status,
            "member_count": member_count,
            "project_count": project_count,
            "created_at": studio.created_at
        }

    @staticmethod
    def get_studio_project_count(db: Session, studio_id: int) -> int:
        """获取工作室项目数量"""
        from app.models.project import Project
        return db.query(Project).filter(Project.studio_id == studio_id).count()

    @staticmethod
    def delete(db: Session, studio_id: int) -> tuple:
        """
        删除工作室（如果有成员则不允许删除）
        返回: (是否成功, 错误信息)
        """
        studio = db.query(Studio).filter(Studio.id == studio_id).first()
        if not studio:
            return False, "工作室不存在"

        # 检查是否有已审核的成员
        member_count = db.query(StudioMember).filter(
            StudioMember.studio_id == studio_id,
            StudioMember.status == "approved"
        ).count()

        if member_count > 0:
            return False, f"该工作室有 {member_count} 名成员，无法删除"

        # 检查是否有进行中的项目
        from app.models.project import Project
        project_count = db.query(Project).filter(
            Project.studio_id == studio_id,
            Project.status.in_(["ongoing", "not_started"])
        ).count()

        if project_count > 0:
            return False, f"该工作室有 {project_count} 个进行中的项目，无法删除"

        db.delete(studio)
        db.commit()
        return True, ""

    @staticmethod
    def get_all_studios(db: Session, page: int = 1, size: int = 10,
                        keyword: Optional[str] = None) -> tuple:
        """
        获取所有工作室列表（管理员用，包含所有状态）
        """
        query = db.query(
            Studio,
            func.count(StudioMember.id).label("member_count")
        ).outerjoin(
            StudioMember,
            (Studio.id == StudioMember.studio_id) & (StudioMember.status == "approved")
        )

        if keyword:
            query = query.filter(Studio.name.contains(keyword))

        query = query.group_by(Studio.id)

        total = query.count()
        results = query.order_by(Studio.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        items = []
        for studio, member_count in results:
            # 安全获取 teacher_name
            teacher_name = ""
            if studio.teacher_id:
                teacher = db.query(User).filter(User.id == studio.teacher_id).first()
                teacher_name = teacher.name if teacher else ""
            item = {
                "id": studio.id,
                "name": studio.name,
                "major": studio.major,
                "teacher_id": studio.teacher_id,
                "teacher_name": teacher_name,
                "description": studio.description,
                "status": studio.status,
                "member_count": member_count,
                "created_at": studio.created_at
            }
            items.append(item)

        return items, total

    @staticmethod
    def get_teacher_studios(db: Session, teacher_id: int) -> List[dict]:
        """
        获取教师负责的所有工作室
        """
        studios = db.query(Studio).filter(Studio.teacher_id == teacher_id).all()
        items = []
        for s in studios:
            member_count = db.query(StudioMember).filter(
                StudioMember.studio_id == s.id,
                StudioMember.status == "approved"
            ).count()
            # 安全获取 teacher_name
            teacher_name = ""
            if s.teacher_id:
                teacher = db.query(User).filter(User.id == s.teacher_id).first()
                teacher_name = teacher.name if teacher else ""
            items.append({
                "id": s.id,
                "name": s.name,
                "major": s.major,
                "teacher_id": s.teacher_id,
                "teacher_name": teacher_name,
                "description": s.description,
                "status": s.status,
                "member_count": member_count,
                "created_at": s.created_at
            })
        return items


studio_crud = StudioCRUD()
