"""
验证码CRUD操作
"""
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.verification_code import VerificationCode


class VerificationCRUD:
    """验证码CRUD操作类"""

    @staticmethod
    def create_code(db: Session, user_id: int, code: str, action: str,
                   email: Optional[str] = None, phone: Optional[str] = None,
                   ip_address: Optional[str] = None) -> VerificationCode:
        """创建验证码"""
        # 使该用户的同类操作验证码失效
        db.query(VerificationCode).filter(
            VerificationCode.user_id == user_id,
            VerificationCode.action == action,
            VerificationCode.is_used == False
        ).update({"is_expired": True})

        verification = VerificationCode(
            user_id=user_id,
            code=code,
            action=action,
            email=email,
            phone=phone,
            is_used=False,
            is_expired=False,
            expires_at=datetime.now() + timedelta(minutes=VerificationCode.EXPIRE_MINUTES),
            ip_address=ip_address
        )
        db.add(verification)
        db.commit()
        db.refresh(verification)
        return verification

    @staticmethod
    def verify_code(db: Session, user_id: int, code: str, action: str) -> Tuple[bool, str]:
        """验证验证码"""
        verification = db.query(VerificationCode).filter(
            VerificationCode.user_id == user_id,
            VerificationCode.code == code,
            VerificationCode.action == action,
            VerificationCode.is_used == False
        ).first()

        if not verification:
            return False, "验证码错误"

        if verification.is_expired:
            return False, "验证码已过期"

        if datetime.now() > verification.expires_at:
            verification.is_expired = True
            db.commit()
            return False, "验证码已过期"

        return True, "验证成功"

    @staticmethod
    def mark_as_used(db: Session, user_id: int, code: str, action: str):
        """标记验证码已使用"""
        verification = db.query(VerificationCode).filter(
            VerificationCode.user_id == user_id,
            VerificationCode.code == code,
            VerificationCode.action == action
        ).first()

        if verification:
            verification.is_used = True
            verification.used_at = datetime.now()
            db.commit()


verification_crud = VerificationCRUD()