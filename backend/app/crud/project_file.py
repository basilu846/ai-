"""
项目资料CRUD
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.models.project_file import ProjectFile


class ProjectFileCRUD:
    """项目资料CRUD"""

    @staticmethod
    def create(db: Session, **kwargs) -> ProjectFile:
        file = ProjectFile(**kwargs)
        db.add(file)
        db.commit()
        db.refresh(file)
        return file

    @staticmethod
    def get_by_id(db: Session, file_id: int) -> Optional[ProjectFile]:
        return db.query(ProjectFile).filter(ProjectFile.id == file_id).first()

    @staticmethod
    def get_list(db: Session, project_id: int, page: int = 1, size: int = 20,
                 file_type: Optional[str] = None) -> Tuple[List[ProjectFile], int]:
        query = db.query(ProjectFile).filter(ProjectFile.project_id == project_id)
        if file_type:
            query = query.filter(ProjectFile.file_type == file_type)
        total = query.count()
        items = query.order_by(ProjectFile.created_at.desc()).offset((page - 1) * size).limit(size).all()
        return list(items), total

    @staticmethod
    def delete(db: Session, file_id: int) -> bool:
        file = ProjectFileCRUD.get_by_id(db, file_id)
        if not file:
            return False
        db.delete(file)
        db.commit()
        return True

    @staticmethod
    def inc_download_count(db: Session, file_id: int):
        file = ProjectFileCRUD.get_by_id(db, file_id)
        if file:
            file.download_count += 1
            db.commit()


project_file_crud = ProjectFileCRUD()
