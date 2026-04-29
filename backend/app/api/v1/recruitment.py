"""
招新管理API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.models.recruitment import Recruitment, RecruitmentApplicant
from app.schemas.recruitment import (
    RecruitmentCreate, RecruitmentUpdate, RecruitmentResponse,
    ApplicantCreate, ApplicantUpdate, ApplicantResponse, RecruitmentListResponse
)
from app.schemas.common import ResponseModel
from app.crud.recruitment import recruitment_crud

router = APIRouter(prefix="/recruitments", tags=["招新管理"])


@router.get("", response_model=ResponseModel[RecruitmentListResponse])
def get_recruitment_list(
    studio_id: Optional[int] = Query(None, description="工作室ID"),
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取招新列表"""
    # 学生只能查看已发布的招新
    role_filter = None if current_user.role in ["admin", "teacher"] else "open"
    items, total = recruitment_crud.get_list(db, page, size, studio_id, status, role_filter)

    result = []
    for item in items:
        applicant_count = db.query(RecruitmentApplicant).filter(
            RecruitmentApplicant.recruitment_id == item.id
        ).count()
        result.append({
            **RecruitmentResponse.model_validate(item).model_dump(),
            "studio_name": item.studio.name if item.studio else None,
            "creator_name": item.creator.name if item.creator else None,
            "applicant_count": applicant_count
        })

    return ResponseModel(data={
        "items": result,
        "total": total,
        "page": page,
        "size": size
    })


@router.get("/{recruitment_id}", response_model=ResponseModel[RecruitmentResponse])
def get_recruitment(recruitment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取招新详情"""
    recruitment = recruitment_crud.get_by_id(db, recruitment_id)
    if not recruitment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="招新不存在")

    applicant_count = db.query(RecruitmentApplicant).filter(
        RecruitmentApplicant.recruitment_id == recruitment_id
    ).count()

    return ResponseModel(data={
        **RecruitmentResponse.model_validate(recruitment).model_dump(),
        "studio_name": recruitment.studio.name if recruitment.studio else None,
        "creator_name": recruitment.creator.name if recruitment.creator else None,
        "applicant_count": applicant_count
    })


@router.post("", response_model=ResponseModel)
def create_recruitment(request: RecruitmentCreate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """创建招新（管理员/教师）"""
    recruitment = recruitment_crud.create(db, request, current_user.id)
    return ResponseModel(message="招新创建成功", data={"id": recruitment.id})


@router.put("/{recruitment_id}", response_model=ResponseModel)
def update_recruitment(recruitment_id: int, request: RecruitmentUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新招新（管理员/教师）"""
    recruitment = recruitment_crud.update(db, recruitment_id, request)
    if not recruitment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="招新不存在")
    return ResponseModel(message="招新更新成功")


@router.delete("/{recruitment_id}", response_model=ResponseModel)
def delete_recruitment(recruitment_id: int, current_user: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    """删除招新（仅管理员）"""
    success = recruitment_crud.delete(db, recruitment_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="招新不存在")
    return ResponseModel(message="招新删除成功")


# 报名管理
@router.get("/{recruitment_id}/applicants", response_model=ResponseModel)
def get_applicants(
    recruitment_id: int,
    status: Optional[str] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取报名列表"""
    items, total = recruitment_crud.get_applicant_list(db, recruitment_id, status, page, size)
    return ResponseModel(data={"items": items, "total": total, "page": page, "size": size})


@router.post("/applicants", response_model=ResponseModel)
def create_applicant(request: ApplicantCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """提交报名（学生）"""
    # 检查是否已报名
    existing = db.query(RecruitmentApplicant).filter(
        RecruitmentApplicant.recruitment_id == request.recruitment_id,
        RecruitmentApplicant.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="您已提交过报名")

    applicant = recruitment_crud.create_applicant(db, request, current_user)
    return ResponseModel(message="报名提交成功", data={"id": applicant.id})


@router.put("/applicants/{applicant_id}", response_model=ResponseModel)
def update_applicant(applicant_id: int, request: ApplicantUpdate, current_user: User = Depends(require_role("admin", "teacher")), db: Session = Depends(get_db)):
    """更新报名状态（管理员/教师）"""
    success = recruitment_crud.update_applicant(db, applicant_id, request)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="报名记录不存在")
    return ResponseModel(message="报名状态更新成功")


@router.get("/my/applications", response_model=ResponseModel)
def get_my_applications(page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取我的报名记录（学生）"""
    items, total = recruitment_crud.get_my_applications(db, current_user.id, page, size)
    return ResponseModel(data={"items": items, "total": total, "page": page, "size": size})