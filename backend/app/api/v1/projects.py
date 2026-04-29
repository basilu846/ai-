"""
项目API路由
"""
from typing import Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.models.project import Project
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectDetail,
    ProjectListResponse, AddProjectMemberRequest
)
from app.schemas.task import TaskCreate, TaskUpdate, TaskListResponse
from app.schemas.common import ResponseModel
from app.services.project import project_service
from app.services.task import task_service
from app.crud.project import project_crud

router = APIRouter(prefix="/projects", tags=["项目管理"])


@router.get("", response_model=ResponseModel[ProjectListResponse])
def get_project_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    status: Optional[str] = Query(None, description="项目状态"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取项目列表
    - 教师：返回自己工作室的项目
    - 学生：返回参与的项目
    """
    result = project_service.get_project_list(
        db, current_user, page, size, studio_id, status
    )
    return ResponseModel(data=result)


@router.post("", response_model=ResponseModel)
def create_project(
    request: ProjectCreate,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    创建项目
    - 仅教师/管理员可操作
    """
    project, error = project_service.create_project(db, request, current_user)
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="项目创建成功", data={"id": project.id})


@router.get("/{project_id}", response_model=ResponseModel[ProjectDetail])
def get_project_detail(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取项目详情
    """
    detail, error = project_service.get_project_detail(db, project_id, current_user)
    if error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )

    return ResponseModel(data=detail)


@router.patch("/{project_id}", response_model=ResponseModel)
def update_project(
    project_id: int,
    request: ProjectUpdate,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    更新项目信息
    """
    result, error = project_service.update_project(
        db, project_id, request, current_user
    )
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="项目更新成功", data=result)


@router.patch("/{project_id}/status", response_model=ResponseModel)
def update_project_status(
    project_id: int,
    status: str = Query(..., description="状态: not_started/ongoing/done/archived"),
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    更新项目状态
    """
    success, error = project_service.update_project_status(
        db, project_id, status, current_user
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="状态更新成功")


@router.delete("/{project_id}", response_model=ResponseModel)
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除项目
    - 管理员/教师/项目负责人可操作
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 权限检查
    if current_user.role == "student" and project.leader_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除此项目")

    if current_user.role == "teacher":
        from app.crud.studio import studio_crud
        studio = studio_crud.get_by_id(db, project.studio_id)
        if not studio or studio.teacher_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权删除此项目")

    project_crud.delete(db, project_id)
    return ResponseModel(message="项目已删除")
def add_project_member(
    project_id: int,
    request: AddProjectMemberRequest,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    添加项目成员
    """
    from app.crud.project import project_crud
    from app.models.project_member import ProjectMember

    # 检查是否已存在
    existing = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == request.user_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该成员已在项目中"
        )

    project_crud.add_member(db, project_id, request.user_id, request.role)
    return ResponseModel(message="成员添加成功")


@router.delete("/{project_id}/members/{user_id}", response_model=ResponseModel)
def remove_project_member(
    project_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    移除项目成员
    - 管理员/教师/项目负责人可操作
    """
    # 权限检查
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if current_user.role == "student" and project.leader_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此项目")

    if current_user.role == "teacher":
        from app.crud.studio import studio_crud
        studio = studio_crud.get_by_id(db, project.studio_id)
        if not studio or studio.teacher_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权操作此项目")

    success = project_crud.remove_member(db, project_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="成员不存在")

    return ResponseModel(message="成员移除成功")


class UpdateMemberRoleRequest(BaseModel):
    """修改成员角色请求"""
    role: str = Field(..., description="角色: leader/member")


@router.patch("/{project_id}/members/{user_id}", response_model=ResponseModel)
def update_project_member_role(
    project_id: int,
    user_id: int,
    request: UpdateMemberRoleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    修改项目成员角色
    - 管理员/教师/项目负责人可操作
    """
    # 权限检查
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if current_user.role == "student" and project.leader_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此项目")

    if current_user.role == "teacher":
        from app.crud.studio import studio_crud
        studio = studio_crud.get_by_id(db, project.studio_id)
        if not studio or studio.teacher_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权操作此项目")

    if request.role not in ["leader", "member"]:
        raise HTTPException(status_code=400, detail="角色必须是 leader 或 member")

    success = project_crud.update_member_role(db, project_id, user_id, request.role)
    if not success:
        raise HTTPException(status_code=404, detail="成员不存在")

    return ResponseModel(message="成员角色已更新")


@router.get("/{project_id}/tasks", response_model=ResponseModel[TaskListResponse])
def get_project_tasks(
    project_id: int,
    status: Optional[str] = Query(None, description="任务状态"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取项目任务列表
    """
    result = task_service.get_task_list(
        db, current_user, page, size, project_id, None, status
    )
    return ResponseModel(data=result)


@router.post("/{project_id}/tasks", response_model=ResponseModel)
def create_task(
    project_id: int,
    request: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建任务
    - 教师或项目负责人可创建
    """
    result, error = task_service.create_task(db, project_id, request, current_user)
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="任务创建成功", data=result)


@router.patch("/{project_id}/tasks/{task_id}", response_model=ResponseModel)
def update_task(
    project_id: int,
    task_id: int,
    request: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    修改任务
    - 教师或项目负责人可修改
    """
    result, error = task_service.update_task(db, task_id, request, current_user)
    if error:
        raise HTTPException(status_code=400, detail=error)

    return ResponseModel(message="任务已更新", data=result)


@router.delete("/{project_id}/tasks/{task_id}", response_model=ResponseModel)
def delete_task(
    project_id: int,
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除任务
    - 教师或项目负责人可删除
    """
    success, error = task_service.delete_task(db, task_id, current_user)
    if not success:
        raise HTTPException(status_code=400, detail=error)

    return ResponseModel(message="任务已删除")
