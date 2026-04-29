"""
用户API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserListResponse, UserListItem
from app.schemas.common import ResponseModel
from app.crud.user import user_crud

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("/search", response_model=ResponseModel)
def search_users(
    keyword: Optional[str] = Query(None, description="关键词搜索姓名或学号"),
    role: Optional[str] = Query(None, description="角色筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    搜索用户（所有登录用户可用）
    - 用于消息中心选择收件人等场景
    """
    items, total = user_crud.get_list(db, page, size, role, keyword)
    
    user_list = []
    for u in items:
        user_list.append({
            "id": u.id,
            "student_id": u.student_id,
            "name": u.name,
            "role": u.role,
            "major": u.major
        })
    
    return ResponseModel(data={
        "items": user_list,
        "total": total,
        "page": page,
        "size": size
    })


@router.get("", response_model=ResponseModel[UserListResponse])
def get_user_list(
    role: Optional[str] = Query(None, description="角色筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    获取用户列表（仅管理员）
    """
    items, total = user_crud.get_list(db, page, size, role, keyword)

    user_list = []
    for u in items:
        user_list.append({
            "id": u.id,
            "student_id": u.student_id,
            "name": u.name,
            "role": u.role,
            "major": u.major,
            "phone": u.phone,
            "email": u.email,
            "is_active": u.is_active,
            "created_at": u.created_at,
            "studio_count": user_crud.get_user_studio_count(db, u.id),
            "project_count": user_crud.get_user_project_count(db, u.id)
        })

    return ResponseModel(data={
        "items": user_list,
        "total": total,
        "page": page,
        "size": size
    })


@router.post("", response_model=ResponseModel)
def create_user(
    request: UserCreate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    创建用户（仅管理员）
    """
    # 检查学号是否已存在
    existing = user_crud.get_by_student_id(db, request.student_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="学号/工号已存在"
        )

    from app.core.config import settings
    user = user_crud.create(
        db=db,
        student_id=request.student_id,
        name=request.name,
        password=settings.DEFAULT_PASSWORD,
        role=request.role,
        major=request.major
    )

    return ResponseModel(message="用户创建成功", data={"id": user.id})


@router.patch("/{user_id}", response_model=ResponseModel)
def update_user(
    user_id: int,
    request: UserUpdate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    更新用户信息（仅管理员）
    """
    user = user_crud.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    update_data = request.model_dump(exclude_unset=True)
    user = user_crud.update(db, user, **update_data)

    return ResponseModel(message="用户更新成功")


@router.delete("/{user_id}", response_model=ResponseModel)
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    删除用户（仅管理员）
    """
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己"
        )

    success = user_crud.delete(db, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return ResponseModel(message="用户删除成功")


@router.post("/{user_id}/reset-password", response_model=ResponseModel)
def reset_user_password(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    重置用户密码（仅管理员）
    """
    user = user_crud.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    from app.core.config import settings
    user_crud.reset_password(db, user, settings.DEFAULT_PASSWORD)

    return ResponseModel(message="密码重置成功，默认密码为 123456")


# ==================== 批量操作接口 ====================

class BatchOperationRequest(BaseModel):
    user_ids: list[int]
    action: str  # enable, disable, reset_password, delete


class BatchRoleUpdateRequest(BaseModel):
    user_ids: list[int]
    role: str


@router.post("/batch/operation", response_model=ResponseModel)
def batch_operation(
    request: BatchOperationRequest,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    批量操作（仅管理员）
    - enable: 启用用户
    - disable: 禁用用户
    - reset_password: 重置密码
    - delete: 删除用户
    """
    from app.core.config import settings

    success_count = 0
    fail_count = 0
    errors = []

    for user_id in request.user_ids:
        if user_id == current_user.id:
            fail_count += 1
            errors.append(f"用户ID {user_id}: 不能操作自己")
            continue

        user = user_crud.get_by_id(db, user_id)
        if not user:
            fail_count += 1
            errors.append(f"用户ID {user_id}: 用户不存在")
            continue

        try:
            if request.action == "enable":
                user_crud.update(db, user, is_active=True)
                success_count += 1
            elif request.action == "disable":
                user_crud.update(db, user, is_active=False)
                success_count += 1
            elif request.action == "reset_password":
                user_crud.reset_password(db, user, settings.DEFAULT_PASSWORD)
                success_count += 1
            elif request.action == "delete":
                user_crud.delete(db, user_id)
                success_count += 1
            else:
                fail_count += 1
                errors.append(f"用户ID {user_id}: 无效的操作")
        except Exception as e:
            fail_count += 1
            errors.append(f"用户ID {user_id}: {str(e)}")

    message = f"操作完成: 成功 {success_count} 个"
    if fail_count > 0:
        message += f"，失败 {fail_count} 个"
        if len(errors) <= 5:
            message += f"，错误: {'; '.join(errors)}"

    return ResponseModel(message=message, data={
        "success": success_count,
        "fail": fail_count,
        "errors": errors[:5]  # 最多返回5个错误
    })


@router.post("/batch/update-role", response_model=ResponseModel)
def batch_update_role(
    request: BatchRoleUpdateRequest,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    批量更新用户角色（仅管理员）
    """
    if request.role not in ["admin", "teacher", "student"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的角色")

    success_count = 0
    fail_count = 0
    errors = []

    for user_id in request.user_ids:
        if user_id == current_user.id:
            fail_count += 1
            errors.append(f"用户ID {user_id}: 不能修改自己的角色")
            continue

        user = user_crud.get_by_id(db, user_id)
        if not user:
            fail_count += 1
            errors.append(f"用户ID {user_id}: 用户不存在")
            continue

        try:
            user_crud.update(db, user, role=request.role)
            success_count += 1
        except Exception as e:
            fail_count += 1
            errors.append(f"用户ID {user_id}: {str(e)}")

    message = f"角色更新完成: 成功 {success_count} 个"
    if fail_count > 0:
        message += f"，失败 {fail_count} 个"

    return ResponseModel(message=message, data={
        "success": success_count,
        "fail": fail_count,
        "errors": errors[:5]
    })
