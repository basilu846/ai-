"""
用户CRUD操作
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.user import User
from app.core.security import get_password_hash, verify_password


class UserCRUD:
    """用户CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_student_id(db: Session, student_id: str) -> Optional[User]:
        """根据学号获取用户"""
        return db.query(User).filter(User.student_id == student_id).first()

    @staticmethod
    def get_by_account(db: Session, account: str) -> Optional[User]:
        """根据账号(学号/工号)获取用户"""
        return db.query(User).filter(
            or_(User.student_id == account, User.phone == account, User.email == account)
        ).first()

    @staticmethod
    def get_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        role: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> tuple:
        """获取用户列表"""
        query = db.query(User)

        if role:
            query = query.filter(User.role == role)

        if keyword:
            query = query.filter(
                or_(
                    User.name.contains(keyword),
                    User.student_id.contains(keyword),
                    User.major.contains(keyword)
                )
            )

        total = query.count()
        items = query.order_by(User.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return items, total

    @staticmethod
    def create(db: Session, student_id: str, name: str, password: str,
               role: str = "student", major: Optional[str] = None) -> User:
        """创建用户"""
        user = User(
            student_id=student_id,
            name=name,
            password=get_password_hash(password),
            role=role,
            major=major,
            is_password_changed=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update_password(db: Session, user: User, new_password: str) -> User:
        """更新密码"""
        user.password = get_password_hash(new_password)
        user.is_password_changed = True
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def reset_password(db: Session, user: User, new_password: str) -> User:
        """重置用户密码（管理员操作）"""
        user.password = get_password_hash(new_password)
        user.is_password_changed = False
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def verify_password(user: User, password: str) -> bool:
        """验证密码"""
        return verify_password(password, user.password)

    @staticmethod
    def update(db: Session, user: User, **kwargs) -> User:
        """更新用户信息"""
        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete(db: Session, user_id: int) -> bool:
        """删除用户"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            db.delete(user)
            db.commit()
            return True
        return False

    @staticmethod
    def is_member_of_studio(db: Session, user_id: int, studio_id: int) -> bool:
        """检查用户是否是工作室成员"""
        from app.models.studio_member import StudioMember
        member = db.query(StudioMember).filter(
            StudioMember.user_id == user_id,
            StudioMember.studio_id == studio_id,
            StudioMember.status == "approved"
        ).first()
        return member is not None

    @staticmethod
    def get_user_studio_count(db: Session, user_id: int) -> int:
        """获取用户参与的工作室数量"""
        from app.models.studio_member import StudioMember
        return db.query(StudioMember).filter(
            StudioMember.user_id == user_id,
            StudioMember.status == "approved"
        ).count()

    @staticmethod
    def get_user_project_count(db: Session, user_id: int) -> int:
        """获取用户参与的项目数量"""
        from app.models.project_member import ProjectMember
        return db.query(ProjectMember).filter(
            ProjectMember.user_id == user_id
        ).count()


user_crud = UserCRUD()
