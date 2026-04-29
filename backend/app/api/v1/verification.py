"""
二次鉴权API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.verification_code import VerificationCodeRequest, VerificationCodeVerify
from app.schemas.common import ResponseModel
from app.crud.verification import verification_crud
import random
import string

router = APIRouter(prefix="/verification", tags=["二次鉴权"])


def generate_code(length: int = 6) -> str:
    """生成随机验证码"""
    return ''.join(random.choices(string.digits, k=length))


@router.post("/send", response_model=ResponseModel)
def send_verification_code(request: VerificationCodeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """发送验证码"""
    # 生成验证码
    code = generate_code()

    # 保存验证码
    verification = verification_crud.create_code(
        db, current_user.id, code, request.action, request.email, request.phone
    )

    # TODO: 实际发送邮件/短信（这里仅模拟）
    # 实际项目中应接入邮件服务或短信网关
    print(f"[模拟] 验证码 {code} 已发送至 {request.email or current_user.email}")

    return ResponseModel(message="验证码已发送", data={"expires_at": verification.expires_at.isoformat()})


@router.post("/verify", response_model=ResponseModel)
def verify_code(request: VerificationCodeVerify, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """验证验证码"""
    success, message = verification_crud.verify_code(db, request.user_id, request.code, request.action)

    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

    # 标记验证码已使用
    verification_crud.mark_as_used(db, request.user_id, request.code, request.action)

    return ResponseModel(message="验证成功", data={"valid": True})


@router.post("/verify-only", response_model=ResponseModel)
def verify_code_only(request: VerificationCodeVerify, db: Session = Depends(get_db)):
    """仅验证验证码（不依赖当前用户，用于敏感操作前验证）"""
    success, message = verification_crud.verify_code(db, request.user_id, request.code, request.action)

    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

    # 标记验证码已使用
    verification_crud.mark_as_used(db, request.user_id, request.code, request.action)

    return ResponseModel(message="验证成功", data={"valid": True})


@router.post("/password-reset/send", response_model=ResponseModel)
def send_password_reset_code(email: str, db: Session = Depends(get_db)):
    """发送密码重置验证码（无需登录）"""
    from app.models.user import User

    # 查找用户
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="该邮箱未注册")

    # 生成验证码
    code = generate_code()

    # 保存验证码
    verification = verification_crud.create_code(db, user.id, code, "reset_password", email=email)

    # TODO: 实际发送邮件
    print(f"[模拟] 密码重置验证码 {code} 已发送至 {email}")

    return ResponseModel(message="验证码已发送", data={"expires_at": verification.expires_at.isoformat()})