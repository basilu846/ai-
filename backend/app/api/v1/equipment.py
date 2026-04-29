"""
设备管理API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.equipment import (
    EquipmentCreate, EquipmentUpdate, EquipmentResponse, EquipmentListResponse,
    ReservationCreate, ReservationUpdate, ReservationResponse, ReservationListResponse
)
from app.schemas.common import ResponseModel
from app.crud.equipment import equipment_crud

router = APIRouter(prefix="/equipment", tags=["设备管理"])


@router.get("", response_model=ResponseModel[EquipmentListResponse])
def get_equipment_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    category: Optional[str] = Query(None, description="设备类别"),
    status: Optional[str] = Query(None, description="状态筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取设备列表"""
    items, total = equipment_crud.get_list(db, page, size, studio_id, category, status, keyword)

    result = []
    for item in items:
        result.append({
            **EquipmentResponse.model_validate(item).model_dump(),
            "studio_name": item.studio.name if item.studio else None,
            "creator_name": item.creator.name if item.creator else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.get("/{equipment_id}", response_model=ResponseModel[EquipmentResponse])
def get_equipment(equipment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取设备详情"""
    equipment = equipment_crud.get_by_id(db, equipment_id)
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    return ResponseModel(data={
        **EquipmentResponse.model_validate(equipment).model_dump(),
        "studio_name": equipment.studio.name if equipment.studio else None,
        "creator_name": equipment.creator.name if equipment.creator else None
    })


@router.post("", response_model=ResponseModel)
def create_equipment(request: EquipmentCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建设备（管理员/教师）"""
    equipment = equipment_crud.create(db, request, current_user.id)
    return ResponseModel(message="设备创建成功", data={"id": equipment.id})


@router.put("/{equipment_id}", response_model=ResponseModel)
def update_equipment(equipment_id: int, request: EquipmentUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新设备（管理员/教师）"""
    equipment = equipment_crud.update(db, equipment_id, request)
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")
    return ResponseModel(message="设备更新成功")


@router.delete("/{equipment_id}", response_model=ResponseModel)
def delete_equipment(equipment_id: int, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """删除设备（仅管理员）"""
    success = equipment_crud.delete(db, equipment_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")
    return ResponseModel(message="设备删除成功")


# 预约管理
@router.get("/reservations", response_model=ResponseModel[ReservationListResponse])
def get_reservation_list(
    equipment_id: Optional[int] = Query(None, description="设备ID"),
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取预约列表"""
    # 学生只能查看自己的预约
    user_filter = None if current_user.role in ["admin", "teacher"] else current_user.id
    items, total = equipment_crud.get_reservation_list(db, page, size, equipment_id, status, user_filter)

    result = []
    for item in items:
        result.append({
            **ReservationResponse.model_validate(item).model_dump(),
            "equipment_name": item.equipment.name if item.equipment else None,
            "user_name": item.user.name if item.user else None,
            "approver_name": item.approver.name if item.approver else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.post("/reservations", response_model=ResponseModel)
def create_reservation(request: ReservationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """创建预约（学生/教师）"""
    # 检查时间冲突
    if equipment_crud.check_time_conflict(db, request.equipment_id, request.start_time, request.end_time):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该时段已被预约")
    reservation = equipment_crud.create_reservation(db, request, current_user.id)
    return ResponseModel(message="预约创建成功", data={"id": reservation.id})


@router.put("/reservations/{reservation_id}", response_model=ResponseModel)
def update_reservation(reservation_id: int, request: ReservationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """更新预约（审批/取消）"""
    success = equipment_crud.update_reservation(db, reservation_id, request, current_user.id, current_user.role)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="预约不存在或无权修改")
    return ResponseModel(message="预约更新成功")


@router.delete("/reservations/{reservation_id}", response_model=ResponseModel)
def cancel_reservation(reservation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """取消预约"""
    success = equipment_crud.cancel_reservation(db, reservation_id, current_user.id, current_user.role)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="取消失败，请检查权限")
    return ResponseModel(message="预约已取消")