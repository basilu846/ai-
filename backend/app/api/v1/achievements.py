"""
成果展示API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.models.achievement import Achievement
from app.schemas.achievement import AchievementCreate, AchievementUpdate, AchievementResponse, AchievementListResponse
from app.schemas.common import ResponseModel
from app.crud.achievement import achievement_crud

router = APIRouter(prefix="/achievements", tags=["成果展示"])


@router.get("", response_model=ResponseModel[AchievementListResponse])
def get_achievement_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    category: Optional[str] = Query(None, description="成果类别"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取成果列表"""
    # 学生只能查看已发布的成果
    status_filter = None if current_user.role in ["admin", "teacher"] else "published"
    items, total = achievement_crud.get_list(db, page, size, studio_id, category, keyword, status_filter)

    result = []
    for item in items:
        result.append({
            **AchievementResponse.model_validate(item).model_dump(),
            "studio_name": item.studio.name if item.studio else None,
            "project_name": item.project.name if item.project else None,
            "creator_name": item.creator.name if item.creator else None
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.get("/{achievement_id}", response_model=ResponseModel[AchievementResponse])
def get_achievement(achievement_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取成果详情"""
    achievement = achievement_crud.get_by_id(db, achievement_id)
    if not achievement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="成果不存在")

    # 增加浏览次数
    achievement_crud.inc_view_count(db, achievement_id)

    return ResponseModel(data={
        **AchievementResponse.model_validate(achievement).model_dump(),
        "studio_name": achievement.studio.name if achievement.studio else None,
        "project_name": achievement.project.name if achievement.project else None,
        "creator_name": achievement.creator.name if achievement.creator else None
    })


@router.post("", response_model=ResponseModel)
def create_achievement(request: AchievementCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建成果（管理员/教师）"""
    achievement = achievement_crud.create(db, request, current_user.id)
    return ResponseModel(message="成果创建成功", data={"id": achievement.id})


@router.put("/{achievement_id}", response_model=ResponseModel)
def update_achievement(achievement_id: int, request: AchievementUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新成果（管理员/教师）"""
    achievement = achievement_crud.update(db, achievement_id, request)
    if not achievement:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="成果不存在")
    return ResponseModel(message="成果更新成功")


@router.delete("/{achievement_id}", response_model=ResponseModel)
def delete_achievement(achievement_id: int, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """删除成果（仅管理员）"""
    success = achievement_crud.delete(db, achievement_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="成果不存在")
    return ResponseModel(message="成果删除成功")