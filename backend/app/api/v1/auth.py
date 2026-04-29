"""
认证API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import (
    LoginRequest, LoginResponse, ChangePasswordRequest,
    UserInfo
)
from app.schemas.common import ResponseModel
from app.services.auth import auth_service

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=ResponseModel[LoginResponse])
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录
    - 支持学号/工号登录
    """
    result, error = auth_service.login(db, request.account, request.password)
    if error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error
        )

    return ResponseModel(data=result)


@router.put("/password", response_model=ResponseModel)
def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    修改密码
    - 需要登录
    - 首次登录必须修改密码
    """
    success, error = auth_service.change_password(
        db, current_user, request.old_password, request.new_password
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="密码修改成功")


@router.get("/me", response_model=ResponseModel[UserInfo])
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息
    """
    return ResponseModel(data=UserInfo.model_validate(current_user))
