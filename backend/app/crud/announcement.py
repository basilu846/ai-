"""
公告与消息CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import json
from app.models.announcement import Announcement, Message, MessageGroup
from app.models.user import User


class AnnouncementCRUD:
    """公告CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, announcement_id: int) -> Optional[Announcement]:
        return db.query(Announcement).filter(Announcement.id == announcement_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 10, category: Optional[str] = None,
                 is_banner: Optional[bool] = None, keyword: Optional[str] = None) -> Tuple[List, int]:
        """获取公告列表"""
        query = db.query(Announcement)

        if category:
            query = query.filter(Announcement.category == category)
        if is_banner is not None:
            query = query.filter(Announcement.is_banner == is_banner)
        if keyword:
            query = query.filter(Announcement.title.contains(keyword))

        total = query.count()
        items = query.order_by(desc(Announcement.is_top), desc(Announcement.published_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create(db: Session, request, user_id: int) -> Announcement:
        """创建公告"""
        announcement = Announcement(
            title=request.title,
            content=request.content,
            category=request.category,
            cover_image=request.cover_image,
            attachments=request.attachments,
            is_top=request.is_top,
            is_banner=request.is_banner,
            publisher_id=user_id,
            published_at=datetime.now()
        )
        db.add(announcement)
        db.commit()
        db.refresh(announcement)
        return announcement

    @staticmethod
    def update(db: Session, announcement_id: int, request) -> Optional[Announcement]:
        """更新公告"""
        announcement = db.query(Announcement).filter(Announcement.id == announcement_id).first()
        if not announcement:
            return None

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(announcement, key):
                setattr(announcement, key, value)

        db.commit()
        db.refresh(announcement)
        return announcement

    @staticmethod
    def delete(db: Session, announcement_id: int) -> bool:
        """删除公告"""
        announcement = db.query(Announcement).filter(Announcement.id == announcement_id).first()
        if not announcement:
            return False
        db.delete(announcement)
        db.commit()
        return True

    @staticmethod
    def inc_view_count(db: Session, announcement_id: int):
        """增加浏览次数"""
        announcement = db.query(Announcement).filter(Announcement.id == announcement_id).first()
        if announcement:
            announcement.view_count = (announcement.view_count or 0) + 1
            db.commit()

    # 消息管理
    @staticmethod
    def get_message_list(db: Session, page: int = 1, size: int = 10, user_id: int = 0,
                        is_read: Optional[bool] = None, message_type: Optional[str] = None) -> Tuple[List, int]:
        """获取消息列表"""
        query = db.query(Message).filter(
            Message.receiver_id == user_id,
            Message.is_deleted == False
        )

        if is_read is not None:
            query = query.filter(Message.is_read == is_read)
        if message_type:
            query = query.filter(Message.type == message_type)

        total = query.count()
        items = query.order_by(desc(Message.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def send_message(db: Session, request, sender_id: int) -> Message:
        """发送消息"""
        message = Message(
            sender_id=sender_id,
            receiver_id=request.receiver_id,
            title=request.title,
            content=request.content,
            type=request.type,
            related_id=request.related_id
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def mark_as_read(db: Session, message_id: int, user_id: int) -> bool:
        """标记消息为已读"""
        message = db.query(Message).filter(
            Message.id == message_id,
            Message.receiver_id == user_id
        ).first()
        if not message:
            return False
        message.is_read = True
        message.read_at = datetime.now()
        db.commit()
        return True

    @staticmethod
    def delete_message(db: Session, message_id: int, user_id: int) -> bool:
        """删除消息"""
        message = db.query(Message).filter(
            Message.id == message_id,
            Message.receiver_id == user_id
        ).first()
        if not message:
            return False
        message.is_deleted = True
        db.commit()
        return True

    @staticmethod
    def get_unread_count(db: Session, user_id: int) -> int:
        """获取未读消息数量"""
        return db.query(Message).filter(
            Message.receiver_id == user_id,
            Message.is_read == False,
            Message.is_deleted == False
        ).count()

    @staticmethod
    def send_group_message(db: Session, request, sender_id: int) -> int:
        """发送群发消息"""
        # 确定目标用户
        target_user_ids = []

        if request.type == "all_users":
            target_user_ids = [u.id for u in db.query(User).all()]
        elif request.type == "all_teachers":
            target_user_ids = [u.id for u in db.query(User).filter(User.role == "teacher").all()]
        elif request.type == "all_students":
            target_user_ids = [u.id for u in db.query(User).filter(User.role == "student").all()]
        elif request.type == "studio" and request.studio_id:
            from app.models.studio_member import StudioMember
            target_user_ids = [m.user_id for m in db.query(StudioMember).filter(
                StudioMember.studio_id == request.studio_id,
                StudioMember.status == "approved"
            ).all()]
        elif request.type == "custom" and request.target_user_ids:
            target_user_ids = request.target_user_ids

        # 创建消息
        for target_id in target_user_ids:
            message = Message(
                sender_id=sender_id,
                receiver_id=target_id,
                title=request.title,
                content=request.content,
                type="notice"
            )
            db.add(message)

        db.commit()
        return len(target_user_ids)


announcement_crud = AnnouncementCRUD()