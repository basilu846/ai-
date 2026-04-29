"""
成果展示CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.models.achievement import Achievement


class AchievementCRUD:
    """成果CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, achievement_id: int) -> Optional[Achievement]:
        return db.query(Achievement).filter(Achievement.id == achievement_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 10, studio_id: Optional[int] = None,
                 category: Optional[str] = None, keyword: Optional[str] = None,
                 status_filter: Optional[str] = None) -> Tuple[List, int]:
        """获取成果列表"""
        query = db.query(Achievement)

        if studio_id:
            query = query.filter(Achievement.studio_id == studio_id)
        if category:
            query = query.filter(Achievement.category == category)
        if keyword:
            query = query.filter(Achievement.title.contains(keyword))
        if status_filter:
            query = query.filter(Achievement.status == status_filter)

        total = query.count()
        items = query.order_by(desc(Achievement.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create(db: Session, request, user_id: int) -> Achievement:
        """创建成果"""
        achievement = Achievement(
            studio_id=request.studio_id,
            title=request.title,
            description=request.description,
            category=request.category,
            cover_image=request.cover_image,
            images=request.images,
            attachments=request.attachments,
            project_id=request.project_id,
            author_ids=request.author_ids,
            author_names=request.author_names,
            result=request.result,
            publish_time=request.publish_time,
            status="draft",
            created_by=user_id
        )
        db.add(achievement)
        db.commit()
        db.refresh(achievement)
        return achievement

    @staticmethod
    def update(db: Session, achievement_id: int, request) -> Optional[Achievement]:
        """更新成果"""
        achievement = db.query(Achievement).filter(Achievement.id == achievement_id).first()
        if not achievement:
            return None

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(achievement, key):
                setattr(achievement, key, value)

        db.commit()
        db.refresh(achievement)
        return achievement

    @staticmethod
    def delete(db: Session, achievement_id: int) -> bool:
        """删除成果"""
        achievement = db.query(Achievement).filter(Achievement.id == achievement_id).first()
        if not achievement:
            return False
        db.delete(achievement)
        db.commit()
        return True

    @staticmethod
    def inc_view_count(db: Session, achievement_id: int):
        """增加浏览次数"""
        achievement = db.query(Achievement).filter(Achievement.id == achievement_id).first()
        if achievement:
            achievement.view_count = (achievement.view_count or 0) + 1
            db.commit()


achievement_crud = AchievementCRUD()