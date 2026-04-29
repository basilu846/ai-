"""
认证服务
"""
from typing import Optional, Tuple
from datetime import timedelta
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import LoginResponse, UserInfo
from app.crud.user import user_crud
from app.core.security import verify_password, create_access_token
from app.core.config import settings


class AuthService:
    """认证服务类"""

    @staticmethod
    def authenticate(db: Session, account: str, password: str) -> Tuple[Optional[User], str]:
        """
        用户认证
        返回: (用户, 错误信息)
        """
        user = user_crud.get_by_account(db, account)
        if not user:
            return None, "账号不存在"

        if not user.is_active:
            return None, "账号已被禁用"

        if not verify_password(password, user.password):
            return None, "密码错误"

        return user, ""

    @staticmethod
    def login(db: Session, account: str, password: str) -> Tuple[Optional[LoginResponse], str]:
        """
        用户登录
        返回: (登录响应, 错误信息)
        """
        user, error = AuthService.authenticate(db, account, password)
        if error:
            return None, error

        # 创建Token
        access_token = create_access_token(
            data={"sub": user.id, "role": user.role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )

        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            is_password_changed=user.is_password_changed,
            user_info=UserInfo.model_validate(user)
        ), ""

    @staticmethod
    def change_password(db: Session, user: User,
                        old_password: str, new_password: str) -> Tuple[bool, str]:
        """
        修改密码
        返回: (是否成功, 错误信息)
        """
        if not verify_password(old_password, user.password):
            return False, "旧密码错误"

        user_crud.update_password(db, user, new_password)
        return True, ""

    @staticmethod
    def create_user_from_student_id(db: Session, student_id: str,
                                     name: str) -> User:
        """
        根据学号创建用户（动态建号）
        默认密码为学号后6位
        """
        # 检查是否已存在
        existing = user_crud.get_by_student_id(db, student_id)
        if existing:
            return existing

        # 学号后6位作为默认密码
        default_password = student_id[-6:] if len(student_id) >= 6 else student_id

        return user_crud.create(
            db=db,
            student_id=student_id,
            name=name,
            password=default_password,
            role="student"
        )


auth_service = AuthService()
