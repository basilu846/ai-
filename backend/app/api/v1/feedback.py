"""
反馈与密码重置请求API路由
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db

logger = logging.getLogger(__name__)
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.common import ResponseModel
from app.crud.feedback import feedback_crud

router = APIRouter(prefix="/feedback", tags=["反馈与建议"])


# ==================== Schema 定义 ====================

class FeedbackCreate(BaseModel):
    type: str = "feedback"
    title: str
    content: str
    is_anonymous: bool = False
    contact: Optional[str] = None


class FeedbackReply(BaseModel):
    reply: str


class FeedbackStatusUpdate(BaseModel):
    status: str  # processing, resolved, rejected


class PasswordResetCreate(BaseModel):
    reason: Optional[str] = None


class PasswordResetProcess(BaseModel):
    action: str  # approved, rejected
    admin_reply: Optional[str] = None


# ==================== 用户反馈接口 ====================

@router.post("", response_model=ResponseModel)
def create_feedback(
    request: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    提交反馈（学生/教师）
    """
    feedback = feedback_crud.create_feedback(
        db=db,
        user_id=current_user.id,
        user_name=current_user.name,
        user_role=current_user.role,
        title=request.title,
        content=request.content,
        feedback_type=request.type,
        is_anonymous=request.is_anonymous,
        contact=request.contact
    )

    return ResponseModel(message="反馈已提交，感谢您的建议", data={"id": feedback.id})


@router.get("/my", response_model=ResponseModel)
def get_my_feedbacks(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我提交的反馈列表
    """
    items, total = feedback_crud.get_user_feedbacks(
        db, current_user.id, page, size
    )

    feedback_list = [{
        "id": f.id,
        "type": f.type,
        "title": f.title,
        "content": f.content,
        "status": f.status,
        "reply": f.reply,
        "replied_at": f.replied_at,
        "created_at": f.created_at
    } for f in items]

    return ResponseModel(data={
        "items": feedback_list,
        "total": total,
        "page": page,
        "size": size
    })


# ==================== 管理员接口 ====================

@router.get("/admin/list", response_model=ResponseModel)
def get_feedback_list(
    status: Optional[str] = Query(None, description="状态筛选"),
    feedback_type: Optional[str] = Query(None, description="类型筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    获取所有反馈列表（仅管理员）
    """
    items, total = feedback_crud.get_feedback_list(
        db, page, size, status, feedback_type, keyword
    )

    feedback_list = [{
        "id": f.id,
        "user_id": f.user_id,
        "user_name": f.user_name if not f.is_anonymous else "匿名",
        "user_role": f.user_role,
        "type": f.type,
        "title": f.title,
        "content": f.content,
        "status": f.status,
        "reply": f.reply,
        "replied_by": f.replied_by,
        "replied_at": f.replied_at,
        "contact": f.contact if not f.is_anonymous else None,
        "created_at": f.created_at
    } for f in items]

    return ResponseModel(data={
        "items": feedback_list,
        "total": total,
        "page": page,
        "size": size
    })


@router.patch("/{feedback_id}/reply", response_model=ResponseModel)
def reply_feedback(
    feedback_id: int,
    request: FeedbackReply,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    回复反馈（仅管理员）
    """
    feedback = feedback_crud.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")

    feedback_crud.reply_feedback(
        db, feedback, request.reply, current_user.id
    )

    return ResponseModel(message="回复成功")


@router.patch("/{feedback_id}/status", response_model=ResponseModel)
def update_feedback_status(
    feedback_id: int,
    request: FeedbackStatusUpdate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    更新反馈状态（仅管理员）
    """
    feedback = feedback_crud.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")

    if request.status not in ["processing", "resolved", "rejected"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的状态")

    feedback_crud.update_feedback_status(db, feedback, request.status)

    return ResponseModel(message="状态更新成功")


@router.get("/admin/pending-count", response_model=ResponseModel)
def get_pending_count(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    获取待处理数量（仅管理员）
    """
    counts = feedback_crud.get_pending_count(db)
    logger.info(f"get_pending_count by user {current_user.id}: {counts}")
    return ResponseModel(data=counts)


# ==================== 密码重置请求接口 ====================

@router.post("/password-reset", response_model=ResponseModel)
def request_password_reset(
    request: PasswordResetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    提交密码重置请求（所有用户）
    """
    feedback = feedback_crud.create_password_reset_request(
        db=db,
        user_id=current_user.id,
        student_id=current_user.student_id,
        name=current_user.name,
        reason=request.reason
    )

    return ResponseModel(message="密码重置请求已提交，请等待管理员处理")


@router.get("/password-reset/admin/list", response_model=ResponseModel)
def get_password_reset_list(
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    获取密码重置请求列表（仅管理员）
    """
    logger.info(f"get_password_reset_list called by user {current_user.id}, status={status}, page={page}, size={size}")
    items, total = feedback_crud.get_password_reset_list(
        db, page, size, status
    )
    logger.info(f"get_password_reset_list result: total={total}, items_count={len(items)}")

    request_list = [{
        "id": r.id,
        "user_id": r.user_id,
        "student_id": r.student_id,
        "name": r.name,
        "reason": r.reason,
        "status": r.status,
        "processed_by": r.processed_by,
        "processed_at": r.processed_at,
        "admin_reply": r.admin_reply,
        "created_at": r.created_at
    } for r in items]

    return ResponseModel(data={
        "items": request_list,
        "total": total,
        "page": page,
        "size": size
    })


@router.patch("/password-reset/{request_id}/process", response_model=ResponseModel)
def process_password_reset(
    request_id: int,
    request: PasswordResetProcess,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """
    处理密码重置请求（仅管理员）
    - approved: 批准并重置密码为默认密码
    - rejected: 驳回请求
    """
    from app.models.feedback import PasswordResetRequest
    pwd_request = db.query(PasswordResetRequest).filter(PasswordResetRequest.id == request_id).first()

    if not pwd_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="请求不存在")

    if pwd_request.status != "pending":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该请求已被处理")

    if request.action not in ["approved", "rejected"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的操作")

    feedback_crud.process_password_reset(
        db, pwd_request, request.action, current_user.id, request.admin_reply
    )

    action_text = "已批准" if request.action == "approved" else "已驳回"
    message = f"密码重置请求{action_text}"
    if request.action == "approved":
        message += "，密码已重置为默认密码 123456"

    return ResponseModel(message=message)
