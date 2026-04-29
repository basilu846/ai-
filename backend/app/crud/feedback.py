"""
反馈CRUD操作
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.feedback import Feedback, PasswordResetRequest


class FeedbackCRUD:
    """反馈CRUD操作类"""

    # ==================== 反馈管理 ====================

    @staticmethod
    def create_feedback(
        db: Session,
        user_id: Optional[int],
        user_name: str,
        user_role: str,
        title: str,
        content: str,
        feedback_type: str = "feedback",
        is_anonymous: bool = False,
        contact: Optional[str] = None
    ) -> Feedback:
        """创建反馈"""
        feedback = Feedback(
            user_id=user_id,
            user_name=user_name,
            user_role=user_role,
            type=feedback_type,
            title=title,
            content=content,
            is_anonymous=is_anonymous,
            contact=contact
        )
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
        return feedback

    @staticmethod
    def get_feedback_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        status: Optional[str] = None,
        feedback_type: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> tuple:
        """获取反馈列表"""
        query = db.query(Feedback)

        if status:
            query = query.filter(Feedback.status == status)
        if feedback_type:
            query = query.filter(Feedback.type == feedback_type)
        if keyword:
            query = query.filter(
                (Feedback.title.contains(keyword)) |
                (Feedback.content.contains(keyword)) |
                (Feedback.user_name.contains(keyword))
            )

        total = query.count()
        items = query.order_by(Feedback.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return items, total

    @staticmethod
    def get_feedback_by_id(db: Session, feedback_id: int) -> Optional[Feedback]:
        """根据ID获取反馈"""
        return db.query(Feedback).filter(Feedback.id == feedback_id).first()

    @staticmethod
    def reply_feedback(
        db: Session,
        feedback: Feedback,
        reply: str,
        replier_id: int
    ) -> Feedback:
        """回复反馈"""
        feedback.reply = reply
        feedback.replied_by = replier_id
        feedback.replied_at = datetime.now()
        feedback.status = "resolved"
        db.commit()
        db.refresh(feedback)
        return feedback

    @staticmethod
    def update_feedback_status(
        db: Session,
        feedback: Feedback,
        status: str
    ) -> Feedback:
        """更新反馈状态"""
        feedback.status = status
        db.commit()
        db.refresh(feedback)
        return feedback

    @staticmethod
    def get_user_feedbacks(
        db: Session,
        user_id: int,
        page: int = 1,
        size: int = 10
    ) -> tuple:
        """获取用户自己的反馈列表"""
        query = db.query(Feedback).filter(Feedback.user_id == user_id)

        total = query.count()
        items = query.order_by(Feedback.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return items, total

    # ==================== 密码重置请求管理 ====================

    @staticmethod
    def create_password_reset_request(
        db: Session,
        user_id: Optional[int],
        student_id: str,
        name: str,
        reason: Optional[str] = None
    ) -> PasswordResetRequest:
        """创建密码重置请求"""
        # 检查是否有待处理的请求
        existing = db.query(PasswordResetRequest).filter(
            PasswordResetRequest.student_id == student_id,
            PasswordResetRequest.status == "pending"
        ).first()

        if existing:
            return existing

        request = PasswordResetRequest(
            user_id=user_id,
            student_id=student_id,
            name=name,
            reason=reason
        )
        db.add(request)
        db.commit()
        db.refresh(request)
        return request

    @staticmethod
    def get_password_reset_list(
        db: Session,
        page: int = 1,
        size: int = 10,
        status: Optional[str] = None
    ) -> tuple:
        """获取密码重置请求列表"""
        query = db.query(PasswordResetRequest)

        if status:
            query = query.filter(PasswordResetRequest.status == status)

        total = query.count()
        items = query.order_by(PasswordResetRequest.created_at.desc()) \
            .offset((page - 1) * size) \
            .limit(size) \
            .all()

        return items, total

    @staticmethod
    def process_password_reset(
        db: Session,
        request: PasswordResetRequest,
        action: str,
        admin_id: int,
        admin_reply: Optional[str] = None
    ) -> PasswordResetRequest:
        """处理密码重置请求"""
        request.status = action
        request.processed_by = admin_id
        request.processed_at = datetime.now()
        request.admin_reply = admin_reply

        # 如果批准，需要重置密码
        if action == "approved":
            from app.crud.user import user_crud
            user = db.query(User).filter(User.id == request.user_id).first()
            if user:
                from app.core.config import settings
                user_crud.reset_password(db, user, settings.DEFAULT_PASSWORD)

        db.commit()
        db.refresh(request)
        return request

    @staticmethod
    def get_pending_count(db: Session) -> dict:
        """获取待处理数量统计"""
        feedback_count = db.query(Feedback).filter(Feedback.status == "pending").count()
        reset_count = db.query(PasswordResetRequest).filter(PasswordResetRequest.status == "pending").count()
        return {
            "feedback_pending": feedback_count,
            "password_reset_pending": reset_count
        }


feedback_crud = FeedbackCRUD()
