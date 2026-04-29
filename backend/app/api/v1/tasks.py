"""
任务API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.task import UpdateTaskStatusRequest, TaskDetail, TaskListResponse, MyTaskItem
from app.schemas.common import ResponseModel
from app.services.task import task_service

router = APIRouter(prefix="/tasks", tags=["任务管理"])


@router.get("/my", response_model=ResponseModel)
def get_my_tasks(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我的任务（学生端）
    """
    result = task_service.get_my_tasks(db, current_user, page, size)
    return ResponseModel(data=result)


@router.get("/{task_id}", response_model=ResponseModel[TaskDetail])
def get_task_detail(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取任务详情
    """
    detail, error = task_service.get_task_detail(db, task_id, current_user)
    if error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )

    return ResponseModel(data=detail)


@router.patch("/{task_id}/status", response_model=ResponseModel)
def update_task_status(
    task_id: int,
    request: UpdateTaskStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新任务状态
    - 学生只能更新自己被指派的任务
    - 状态变更后自动重算项目进度
    """
    result, error = task_service.update_task_status(
        db, task_id, request.status, current_user
    )
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return ResponseModel(message="状态更新成功", data=result)
