"""
公共API路由（无需登录）
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from app.core.database import get_db
from app.schemas.studio import StudioApplyRequest
from app.schemas.common import ResponseModel
from app.services.studio import studio_service
from app.crud.user import user_crud
from app.models.user import User
from app.core.security import get_password_hash

router = APIRouter(prefix="/public", tags=["公共接口"])


# 注册请求 Schema
class RegisterRequest(BaseModel):
    student_id: str = Field(..., min_length=3, max_length=20, description="学号/工号")
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    role: str = Field(default="student", description="角色：student/teacher")
    major: Optional[str] = Field(None, max_length=100, description="专业")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    email: Optional[str] = Field(None, max_length=100, description="邮箱")


@router.post("/register", response_model=ResponseModel)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    用户注册（公开接口）
    - 无需登录
    - 学号/工号全局唯一
    - 默认密码为 123456（首次登录后需修改）
    """
    # 检查学号是否已存在
    existing = user_crud.get_by_student_id(db, request.student_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该学号/工号已被注册"
        )

    # 创建用户
    user = user_crud.create(
        db=db,
        student_id=request.student_id,
        name=request.name,
        password=request.password,
        role=request.role,
        major=request.major
    )

    # 可选：更新手机号和邮箱（通过 update）
    if request.phone or request.email:
        update_data = {}
        if request.phone:
            update_data["phone"] = request.phone
        if request.email:
            update_data["email"] = request.email
        if update_data:
            user = user_crud.update(db, user, **update_data)

    return ResponseModel(
        message="注册成功，请使用学号/工号和密码登录",
        data={
            "id": user.id,
            "student_id": user.student_id,
            "name": user.name,
            "role": user.role
        }
    )


@router.post("/studios/{studio_id}/apply", response_model=ResponseModel)
def apply_studio(
    studio_id: int,
    request: StudioApplyRequest,
    db: Session = Depends(get_db)
):
    """
    游客申请加入工作室
    - 无需登录
    - 学号作为临时身份标识
    """
    success, error = studio_service.apply_studio(db, studio_id, request)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="申请提交成功，请等待审核")


@router.get("/studios", response_model=ResponseModel)
def get_studio_list(
    page: int = 1,
    size: int = 10,
    keyword: str = None,
    major: str = None,
    db: Session = Depends(get_db)
):
    """
    获取工作室大厅列表
    - 无需登录
    - 支持分页和筛选
    """
    result = studio_service.get_studio_list(db, page, size, keyword, major)
    return ResponseModel(data=result)


@router.get("/studios/{studio_id}", response_model=ResponseModel)
def get_studio_detail(
    studio_id: int,
    db: Session = Depends(get_db)
):
    """
    获取工作室详情
    - 无需登录
    """
    detail = studio_service.get_studio_detail(db, studio_id)
    if not detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工作室不存在"
        )

    return ResponseModel(data=detail)
