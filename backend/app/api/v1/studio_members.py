"""
工作室成员API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.studio_member import ReviewApplicationRequest
from app.schemas.common import ResponseModel
from app.services.studio import studio_service

router = APIRouter(prefix="/studio-members", tags=["工作室成员"])


@router.patch("/{member_id}/review", response_model=ResponseModel)
def review_application(
    member_id: int,
    request: ReviewApplicationRequest,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """
    审核申请
    - 仅工作室负责人可操作
    - 审核通过时自动创建用户账号
    """
    success, error = studio_service.review_application(
        db, member_id, current_user, request.action, request.reject_reason
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    action_text = "通过" if request.action == "approve" else "拒绝"
    message = f"已{action_text}申请"
    if request.action == "approve":
        message += "，系统已创建/关联账号"

    return ResponseModel(message=message)
