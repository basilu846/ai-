"""
工作室API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.studio import (
    MyStudioItem, ApplicationListResponse, StudioCreate, StudioUpdate
)
from app.services.studio import studio_service
from app.crud import studio_crud

router = APIRouter(prefix="/studios", tags=["工作室"])


@router.get("/my", response_model=ResponseModel)
def get_my_studios(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我的工作室列表
    - 教师：返回负责的工作室
    - 学生：返回已加入的工作室
    """
    studios = studio_service.get_my_studios(db, current_user)
    return ResponseModel(data=studios)


@router.get("/my/applications", response_model=ResponseModel[ApplicationListResponse])
def get_my_applications(
    status: Optional[str] = Query(None, description="筛选状态: pending/approved/rejected"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取申请列表（根据用户角色返回不同数据）
    - 学生：只能查看自己的申请
    - 教师：只能查看自己工作室的申请
    - 管理员：如果未指定状态，默认查看所有待审核的申请（pending状态）
    """
    # 教师如果未指定状态，默认只返回pending状态的申请
    if current_user.role in ["admin", "teacher"] and status is None:
        status = "pending"

    result = studio_service.get_applications(db, current_user, page, size, status)
    return ResponseModel(data=result)


@router.get("/admin/applications", response_model=ResponseModel[ApplicationListResponse])
def get_admin_applications(
    status: Optional[str] = Query(None, description="筛选状态: pending/approved/rejected"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    获取所有申请（用于教师/管理员审核页面）
    - 支持按状态筛选
    - 管理员：查看所有申请
    - 教师：查看自己工作室的申请
    """
    result = studio_service.get_applications(db, current_user, page, size, status)
    return ResponseModel(data=result)


# ==================== 管理员/教师工作室管理接口 ====================

@router.get("/admin/all", response_model=ResponseModel)
def get_all_studios_admin(
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    获取所有工作室列表（仅管理员，可以看到所有工作室）
    """
    items, total = studio_crud.get_all_studios(db, page, size, keyword)
    return ResponseModel(data={
        "items": items,
        "total": total,
        "page": page,
        "size": size
    })


@router.get("/teacher/my-studios", response_model=ResponseModel)
def get_teacher_studios(
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    获取工作室列表（教师/管理员）
    - 教师：获取自己负责的工作室
    - 管理员：获取所有工作室（包含已停用的）
    """
    if current_user.role == "teacher":
        studios = studio_crud.get_teacher_studios(db, current_user.id)
    else:
        # 管理员获取所有工作室（包含所有状态）
        items, _ = studio_crud.get_all_studios(db, 1, 1000)
        studios = items
    return ResponseModel(data=studios)


@router.delete("/{studio_id}", response_model=ResponseModel)
def delete_studio(
    studio_id: int,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    删除工作室（仅管理员/教师）
    - 有成员或进行中项目的工作室不允许删除
    """
    studio = studio_crud.get_by_id(db, studio_id)
    if not studio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="工作室不存在")

    # 教师只能删除自己负责的工作室
    if current_user.role == "teacher" and studio.teacher_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此工作室")

    success, error = studio_crud.delete(db, studio_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    return ResponseModel(message="工作室删除成功")


@router.post("", response_model=ResponseModel)
def create_studio(
    request: StudioCreate,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    创建工作室（仅管理员/教师）
    """
    # 如果是教师，自动将创建者设为负责人
    teacher_id = current_user.id if current_user.role == "teacher" else request.teacher_id

    studio = studio_crud.create(
        db=db,
        name=request.name,
        major=request.major,
        teacher_id=teacher_id,
        description=request.description
    )

    return ResponseModel(data={
        "id": studio.id,
        "name": studio.name,
        "major": studio.major,
        "teacher_id": studio.teacher_id
    })


@router.put("/{studio_id}", response_model=ResponseModel)
def update_studio(
    studio_id: int,
    request: StudioUpdate,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    更新工作室信息（仅管理员/教师）
    """
    studio = studio_crud.get_by_id(db, studio_id)
    if not studio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工作室不存在"
        )

    # 检查权限：教师只能修改自己负责的工作室
    if current_user.role == "teacher" and studio.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改此工作室"
        )

    updated = studio_crud.update(
        db=db,
        studio=studio,
        name=request.name,
        major=request.major,
        description=request.description,
        status=request.status
    )

    return ResponseModel(data={
        "id": updated.id,
        "name": updated.name,
        "major": updated.major,
        "status": updated.status
    })


@router.get("/{studio_id}/members", response_model=ResponseModel)
def get_studio_members(
    studio_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取工作室成员列表
    """
    members, total = studio_service.get_studio_members(db, studio_id, page, size)

    member_list = []
    for m in members:
        member_list.append({
            "id": m.id,
            "studio_id": m.studio_id,
            "user_id": m.user_id,
            "student_id": m.student_id,
            "name": m.name,
            "status": m.status,
            "created_at": m.created_at
        })

    return ResponseModel(data={
        "items": member_list,
        "total": total,
        "page": page,
        "size": size
    })


class LoggedInApplyRequest(BaseModel):
    """已登录用户申请加入工作室请求"""
    apply_reason: Optional[str] = Field(None, description="申请理由")


@router.post("/{studio_id}/apply", response_model=ResponseModel)
def apply_studio_loggedin(
    studio_id: int,
    request: LoggedInApplyRequest = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    已登录用户申请加入工作室
    - 需要登录
    """
    if request is None:
        request = LoggedInApplyRequest()

    success, error = studio_service.apply_studio_loggedin(db, studio_id, current_user, request.apply_reason)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="申请提交成功，请等待审核")
