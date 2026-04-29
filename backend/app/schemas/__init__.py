# Schemas Module
from app.schemas.user import (
    LoginRequest, LoginResponse, ChangePasswordRequest,
    UserCreate, UserUpdate, UserInfo, UserListItem, UserListResponse
)
from app.schemas.studio import (
    StudioApplyRequest, StudioCreate, StudioUpdate,
    StudioDetail, StudioListItem, StudioListResponse, MyStudioItem
)
from app.schemas.studio_member import (
    ReviewApplicationRequest, StudioMemberItem,
    ApplicationItem, ApplicationListResponse
)
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectMemberItem,
    ProjectDetail, ProjectListItem, ProjectListResponse,
    AddProjectMemberRequest
)
from app.schemas.task import (
    TaskCreate, TaskUpdate, UpdateTaskStatusRequest,
    TaskItem, TaskDetail, TaskListResponse, MyTaskItem
)
from app.schemas.common import ResponseModel, PageResponse, ErrorResponse

__all__ = [
    # user
    "LoginRequest", "LoginResponse", "ChangePasswordRequest",
    "UserCreate", "UserUpdate", "UserInfo", "UserListItem", "UserListResponse",
    # studio
    "StudioApplyRequest", "StudioCreate", "StudioUpdate",
    "StudioDetail", "StudioListItem", "StudioListResponse", "MyStudioItem",
    # studio_member
    "ReviewApplicationRequest", "StudioMemberItem",
    "ApplicationItem", "ApplicationListResponse",
    # project
    "ProjectCreate", "ProjectUpdate", "ProjectMemberItem",
    "ProjectDetail", "ProjectListItem", "ProjectListResponse",
    "AddProjectMemberRequest",
    # task
    "TaskCreate", "TaskUpdate", "UpdateTaskStatusRequest",
    "TaskItem", "TaskDetail", "TaskListResponse", "MyTaskItem",
    # common
    "ResponseModel", "PageResponse", "ErrorResponse"
]
