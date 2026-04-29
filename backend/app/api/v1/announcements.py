"""
公告与消息API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.announcement import (
    AnnouncementCreate, AnnouncementUpdate, AnnouncementResponse, AnnouncementListResponse,
    MessageCreate, MessageGroupCreate, MessageResponse, MessageListResponse
)
from app.schemas.common import ResponseModel
from app.crud.announcement import announcement_crud

router = APIRouter(prefix="/announcements", tags=["公告管理"])


@router.get("", response_model=ResponseModel[AnnouncementListResponse])
def get_announcement_list(
    category: Optional[str] = Query(None, description="类别筛选"),
    is_banner: Optional[bool] = Query(None, description="是否横幅"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取公告列表"""
    items, total = announcement_crud.get_list(db, page, size, category, is_banner, keyword)

    result = []
    for item in items:
        result.append({
            **AnnouncementResponse.model_validate(item).model_dump(),
            "publisher_name": item.publisher.name if item.publisher else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.get("/{announcement_id}", response_model=ResponseModel[AnnouncementResponse])
def get_announcement(announcement_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取公告详情"""
    announcement = announcement_crud.get_by_id(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")

    # 增加浏览次数
    announcement_crud.inc_view_count(db, announcement_id)

    return ResponseModel(data={
        **AnnouncementResponse.model_validate(announcement).model_dump(),
        "publisher_name": announcement.publisher.name if announcement.publisher else None
    })


@router.post("", response_model=ResponseModel)
def create_announcement(request: AnnouncementCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建公告（管理员/教师）"""
    announcement = announcement_crud.create(db, request, current_user.id)
    return ResponseModel(message="公告创建成功", data={"id": announcement.id})


@router.put("/{announcement_id}", response_model=ResponseModel)
def update_announcement(announcement_id: int, request: AnnouncementUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新公告（管理员/教师）"""
    announcement = announcement_crud.update(db, announcement_id, request)
    if not announcement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")
    return ResponseModel(message="公告更新成功")


@router.delete("/{announcement_id}", response_model=ResponseModel)
def delete_announcement(announcement_id: int, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """删除公告（仅管理员）"""
    success = announcement_crud.delete(db, announcement_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="公告不存在")
    return ResponseModel(message="公告删除成功")


# 消息中心
message_router = APIRouter(prefix="/messages", tags=["消息中心"])


@message_router.get("", response_model=ResponseModel[MessageListResponse])
def get_message_list(
    is_read: Optional[bool] = Query(None, description="是否已读"),
    message_type: Optional[str] = Query(None, description="消息类型"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取消息列表"""
    items, total = announcement_crud.get_message_list(db, page, size, current_user.id, is_read, message_type)

    result = []
    for item in items:
        result.append({
            **MessageResponse.model_validate(item).model_dump(),
            "sender_name": item.sender.name if item.sender else None,
            "receiver_name": item.receiver.name if item.receiver else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@message_router.post("", response_model=ResponseModel)
def send_message(request: MessageCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """发送消息"""
    message = announcement_crud.send_message(db, request, current_user.id)
    return ResponseModel(message="消息发送成功", data={"id": message.id})


@message_router.put("/{message_id}/read", response_model=ResponseModel)
def mark_as_read(message_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """标记消息为已读"""
    success = announcement_crud.mark_as_read(db, message_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="消息不存在")
    return ResponseModel(message="消息已标记为已读")


@message_router.delete("/{message_id}", response_model=ResponseModel)
def delete_message(message_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """删除消息"""
    success = announcement_crud.delete_message(db, message_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="删除失败")
    return ResponseModel(message="消息已删除")


@message_router.get("/unread-count", response_model=ResponseModel)
def get_unread_count(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取未读消息数量"""
    count = announcement_crud.get_unread_count(db, current_user.id)
    return ResponseModel(data={"count": count})


# 群发消息
@message_router.post("/group", response_model=ResponseModel)
def send_group_message(request: MessageGroupCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """发送群发消息（管理员/教师）"""
    count = announcement_crud.send_group_message(db, request, current_user.id)
    return ResponseModel(message=f"消息已发送给{count}人", data={"count": count})