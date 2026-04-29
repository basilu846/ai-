"""
设备管理CRUD操作
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime
from app.models.equipment import Equipment, EquipmentReservation


class EquipmentCRUD:
    """设备CRUD操作类"""

    @staticmethod
    def get_by_id(db: Session, equipment_id: int) -> Optional[Equipment]:
        return db.query(Equipment).filter(Equipment.id == equipment_id).first()

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 10, studio_id: Optional[int] = None,
                 category: Optional[str] = None, status: Optional[str] = None,
                 keyword: Optional[str] = None) -> Tuple[List, int]:
        """获取设备列表"""
        query = db.query(Equipment)

        if studio_id:
            query = query.filter(Equipment.studio_id == studio_id)
        if category:
            query = query.filter(Equipment.category == category)
        if status:
            query = query.filter(Equipment.status == status)
        if keyword:
            query = query.filter(Equipment.name.contains(keyword))

        total = query.count()
        items = query.order_by(desc(Equipment.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def create(db: Session, request, user_id: int) -> Equipment:
        """创建设备"""
        equipment = Equipment(
            studio_id=request.studio_id,
            name=request.name,
            category=request.category,
            model=request.model,
            serial_number=request.serial_number,
            purchase_date=request.purchase_date,
            price=request.price,
            location=request.location,
            description=request.description,
            image_url=request.image_url,
            status="available",
            created_by=user_id
        )
        db.add(equipment)
        db.commit()
        db.refresh(equipment)
        return equipment

    @staticmethod
    def update(db: Session, equipment_id: int, request) -> Optional[Equipment]:
        """更新设备"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not equipment:
            return None

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None and hasattr(equipment, key):
                setattr(equipment, key, value)

        db.commit()
        db.refresh(equipment)
        return equipment

    @staticmethod
    def delete(db: Session, equipment_id: int) -> bool:
        """删除设备"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not equipment:
            return False
        db.delete(equipment)
        db.commit()
        return True

    # 预约管理
    @staticmethod
    def get_reservation_list(db: Session, page: int = 1, size: int = 10,
                             equipment_id: Optional[int] = None, status: Optional[str] = None,
                             user_id: Optional[int] = None) -> Tuple[List, int]:
        """获取预约列表"""
        query = db.query(EquipmentReservation)

        if equipment_id:
            query = query.filter(EquipmentReservation.equipment_id == equipment_id)
        if status:
            query = query.filter(EquipmentReservation.status == status)
        if user_id:
            query = query.filter(EquipmentReservation.user_id == user_id)

        total = query.count()
        items = query.order_by(desc(EquipmentReservation.created_at)).offset((page - 1) * size).limit(size).all()
        return items, total

    @staticmethod
    def check_time_conflict(db: Session, equipment_id: int, start_time: datetime, end_time: datetime) -> bool:
        """检查时间冲突"""
        conflict = db.query(EquipmentReservation).filter(
            EquipmentReservation.equipment_id == equipment_id,
            EquipmentReservation.status.in_(["pending", "approved"]),
            EquipmentReservation.start_time < end_time,
            EquipmentReservation.end_time > start_time
        ).first()
        return conflict is not None

    @staticmethod
    def create_reservation(db: Session, request, user_id: int) -> EquipmentReservation:
        """创建预约"""
        reservation = EquipmentReservation(
            equipment_id=request.equipment_id,
            user_id=user_id,
            start_time=request.start_time,
            end_time=request.end_time,
            purpose=request.purpose,
            status="pending"
        )
        db.add(reservation)
        db.commit()
        db.refresh(reservation)
        return reservation

    @staticmethod
    def update_reservation(db: Session, reservation_id: int, request, user_id: int, role: str) -> bool:
        """更新预约"""
        reservation = db.query(EquipmentReservation).filter(EquipmentReservation.id == reservation_id).first()
        if not reservation:
            return False

        # 检查权限（管理员/教师或审批人）
        if role != "admin" and role != "teacher" and reservation.approver_id != user_id:
            return False

        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(reservation, key):
                setattr(reservation, key, value)

        db.commit()
        return True

    @staticmethod
    def cancel_reservation(db: Session, reservation_id: int, user_id: int, role: str) -> bool:
        """取消预约"""
        reservation = db.query(EquipmentReservation).filter(EquipmentReservation.id == reservation_id).first()
        if not reservation:
            return False

        # 检查权限（创建者或管理员/教师）
        if role != "admin" and role != "teacher" and reservation.user_id != user_id:
            return False

        reservation.status = "cancelled"
        db.commit()
        return True


equipment_crud = EquipmentCRUD()