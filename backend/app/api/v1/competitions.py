"""
竞赛管理API路由
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.competition import (
    CompetitionCreate, CompetitionUpdate, CompetitionResponse, CompetitionListResponse,
    TeamCreate, TeamUpdate, TeamResponse,
    ProgressCreate, ProgressUpdate, ProgressResponse
)
from app.schemas.common import ResponseModel
from app.crud.competition import competition_crud

router = APIRouter(prefix="/competitions", tags=["竞赛管理"])


@router.get("", response_model=ResponseModel[CompetitionListResponse])
def get_competition_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    level: Optional[str] = Query(None, description="竞赛级别"),
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取竞赛列表"""
    items, total = competition_crud.get_list(db, page, size, studio_id, level, status)

    result = []
    for item in items:
        result.append({
            **CompetitionResponse.model_validate(item).model_dump(),
            "studio_name": item.studio.name if item.studio else None,
            "creator_name": item.creator.name if item.creator else None,
            "team_count": len(item.teams) if item.teams else 0
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.get("/{competition_id}", response_model=ResponseModel[CompetitionResponse])
def get_competition(competition_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取竞赛详情"""
    competition = competition_crud.get_by_id(db, competition_id)
    if not competition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="竞赛不存在")

    return ResponseModel(data={
        **CompetitionResponse.model_validate(competition).model_dump(),
        "studio_name": competition.studio.name if competition.studio else None,
        "creator_name": competition.creator.name if competition.creator else None,
        "team_count": len(competition.teams) if competition.teams else 0
    })


@router.post("", response_model=ResponseModel)
def create_competition(request: CompetitionCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建竞赛（管理员/教师）"""
    competition = competition_crud.create(db, request, current_user.id)
    return ResponseModel(message="竞赛创建成功", data={"id": competition.id})


@router.put("/{competition_id}", response_model=ResponseModel)
def update_competition(competition_id: int, request: CompetitionUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新竞赛（管理员/教师）"""
    competition = competition_crud.update(db, competition_id, request)
    if not competition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="竞赛不存在")
    return ResponseModel(message="竞赛更新成功")


@router.delete("/{competition_id}", response_model=ResponseModel)
def delete_competition(competition_id: int, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """删除竞赛（仅管理员）"""
    success = competition_crud.delete(db, competition_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="竞赛不存在")
    return ResponseModel(message="竞赛删除成功")


# 团队管理
@router.get("/{competition_id}/teams", response_model=ResponseModel)
def get_teams(competition_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取团队列表"""
    teams = competition_crud.get_teams_by_competition(db, competition_id)
    result = [{
        **TeamResponse.model_validate(t).model_dump(),
        "leader_name": t.leader.name if t.leader else None,
        "member_count": len(t.members) if t.members else 0
    } for t in teams]
    return ResponseModel(data={"items": result, "total": len(result)})


@router.post("/teams", response_model=ResponseModel)
def create_team(request: TeamCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """创建/加入团队（学生）"""
    team = competition_crud.create_team(db, request, current_user.id)
    return ResponseModel(message="团队创建成功", data={"id": team.id})


@router.put("/teams/{team_id}", response_model=ResponseModel)
def update_team(team_id: int, request: TeamUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """更新团队（负责人/教师）"""
    success = competition_crud.update_team(db, team_id, request, current_user.id, current_user.role)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="团队不存在或无权修改")
    return ResponseModel(message="团队更新成功")


@router.delete("/teams/{team_id}", response_model=ResponseModel)
def delete_team(team_id: int, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """删除团队（管理员/教师）"""
    success = competition_crud.delete_team(db, team_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="团队不存在")
    return ResponseModel(message="团队删除成功")


# 进度管理
@router.get("/teams/{team_id}/progress", response_model=ResponseModel)
def get_progress_list(team_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取进度列表"""
    progress_list = competition_crud.get_progress_list(db, team_id)
    result = [{
        **ProgressResponse.model_validate(p).model_dump(),
        "submitter_name": p.submitter.name if p.submitter else None
    } for p in progress_list]
    return ResponseModel(data={"items": result, "total": len(result)})


@router.post("/progress", response_model=ResponseModel)
def create_progress(request: ProgressCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """提交进度（团队成员）"""
    progress = competition_crud.create_progress(db, request, current_user.id)
    return ResponseModel(message="进度提交成功", data={"id": progress.id})


@router.put("/progress/{progress_id}", response_model=ResponseModel)
def update_progress(progress_id: int, request: ProgressUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """更新进度"""
    success = competition_crud.update_progress(db, progress_id, request, current_user.id, current_user.role)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="进度不存在或无权修改")
    return ResponseModel(message="进度更新成功")