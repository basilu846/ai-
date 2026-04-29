"""
项目资料API路由
"""
from typing import Optional, List
import os
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.project_file import ProjectFileCreate, ProjectFileListResponse, ProjectFileResponse
from app.schemas.common import ResponseModel
from app.crud.project_file import project_file_crud
from app.services.project import project_service

router = APIRouter(prefix="/projects/{project_id}/files", tags=["项目资料"])


@router.get("", response_model=ResponseModel[ProjectFileListResponse])
def get_project_files(
    project_id: int,
    file_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取项目资料列表"""
    # 权限检查：学生必须是项目成员，教师/管理员可查看
    if current_user.role == "student":
        from app.models.project_member import ProjectMember
        membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()
        if not membership:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此项目")

    items, total = project_file_crud.get_list(db, project_id, page, size, file_type)

    result = []
    for item in items:
        result.append({
            **ProjectFileResponse.model_validate(item).model_dump(),
            "uploader_name": item.uploader.name if item.uploader else ""
        })

    return ResponseModel(data={"items": result, "total": total, "page": page, "size": size})


@router.post("", response_model=ResponseModel)
async def upload_project_file(
    project_id: int,
    name: str = Form(...),
    file_type: str = Form(default="document"),
    description: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """上传项目资料（教师/管理员）"""

    file_path_str = None
    file_size_val = 0

    # 处理文件上传
    if file and file.filename:
        upload_dir = f"uploads/project_{project_id}"
        os.makedirs(upload_dir, exist_ok=True)
        file_path_str = os.path.join(upload_dir, file.filename)

        content = await file.read()
        with open(file_path_str, "wb") as f:
            f.write(content)
        file_size_val = len(content)
    else:
        # 没有上传文件时使用名称作为占位
        file_path_str = None

    project_file = project_file_crud.create(
        db,
        project_id=project_id,
        name=name,
        file_type=file_type,
        description=description or "",
        file_path=file_path_str,
        file_size=file_size_val,
        upload_by=current_user.id
    )

    return ResponseModel(message="资料上传成功", data={"id": project_file.id})


@router.delete("/{file_id}", response_model=ResponseModel)
def delete_project_file(
    project_id: int,
    file_id: int,
    current_user: User = Depends(require_role("admin", "teacher")),
    db: Session = Depends(get_db)
):
    """删除项目资料"""
    success = project_file_crud.delete(db, file_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资料不存在")
    return ResponseModel(message="资料删除成功")


@router.post("/{file_id}/download", response_model=ResponseModel)
def download_project_file(
    project_id: int,
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """记录下载（实际下载通过静态文件服务）"""
    project_file = project_file_crud.get_by_id(db, file_id)
    if not project_file or project_file.project_id != project_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资料不存在")

    project_file_crud.inc_download_count(db, file_id)
    return ResponseModel(data={"file_path": project_file.file_path, "name": project_file.name})
