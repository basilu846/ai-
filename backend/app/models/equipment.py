"""
设备管理模型
"""
from sqlalchemy import Column, BigInteger, String, Text, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Equipment(Base):
    """设备模型"""
    __tablename__ = "equipment"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    studio_id = Column(BigInteger, ForeignKey("studios.id", ondelete="CASCADE"), nullable=False, comment="所属工作室ID")
    name = Column(String(100), nullable=False, comment="设备名称")
    category = Column(Enum("computer", "printer", "measuring", "experimental", "other"), default="other",
                      nullable=False, comment="设备类别：电脑/打印机/测量仪器/实验设备/其他")
    model = Column(String(100), comment="设备型号")
    serial_number = Column(String(100), unique=True, comment="设备序列号")
    purchase_date = Column(DateTime, comment="购买日期")
    price = Column(String(50), comment="设备价格")
    status = Column(Enum("available", "in_use", "maintenance", "scrapped"), default="available",
                    nullable=False, comment="状态：可用/使用中/维护中/已报废")
    location = Column(String(100), comment="存放位置")
    description = Column(Text, comment="设备描述")
    image_url = Column(String(500), comment="设备图片")
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    studio = relationship("Studio", back_populates="equipment")
    creator = relationship("User", foreign_keys=[created_by])
    reservations = relationship("EquipmentReservation", back_populates="equipment", cascade="all, delete-orphan")


class EquipmentReservation(Base):
    """设备预约模型"""
    __tablename__ = "equipment_reservations"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    equipment_id = Column(BigInteger, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, comment="设备ID")
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, comment="预约人ID")
    start_time = Column(DateTime, nullable=False, comment="预约开始时间")
    end_time = Column(DateTime, nullable=False, comment="预约结束时间")
    purpose = Column(Text, comment="使用目的")
    status = Column(Enum("pending", "approved", "rejected", "cancelled", "completed"), default="pending",
                   nullable=False, comment="状态：待审核/已通过/已拒绝/已取消/已归还")
    approver_id = Column(BigInteger, ForeignKey("users.id"), comment="审批人ID")
    approver_remark = Column(Text, comment="审批备注")
    actual_return_time = Column(DateTime, comment="实际归还时间")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    # 关联
    equipment = relationship("Equipment", back_populates="reservations")
    user = relationship("User", foreign_keys=[user_id])
    approver = relationship("User", foreign_keys=[approver_id])