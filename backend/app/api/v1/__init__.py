# API v1 Module
from fastapi import APIRouter
from app.api.v1 import auth, public, studios, studio_members, projects, tasks, users
from app.api.v1 import recruitment, achievements, competitions, attendance, equipment, announcements, verification, dashboard
from app.api.v1 import feedback, project_files
from app.api.v1.announcements import message_router

api_router = APIRouter(prefix="/api/v1")

# 认证接口
api_router.include_router(auth.router)

# 公共接口（无需登录）
api_router.include_router(public.router)

# 工作室接口
api_router.include_router(studios.router)

# 工作室成员接口
api_router.include_router(studio_members.router)

# 项目接口
api_router.include_router(projects.router)

# 项目资料接口
api_router.include_router(project_files.router)

# 任务接口
api_router.include_router(tasks.router)

# 用户管理接口
api_router.include_router(users.router)

# 招新管理接口
api_router.include_router(recruitment.router)

# 成果展示接口
api_router.include_router(achievements.router)

# 竞赛管理接口
api_router.include_router(competitions.router)

# 考勤管理接口
api_router.include_router(attendance.router)

# 设备管理接口
api_router.include_router(equipment.router)

# 公告管理接口
api_router.include_router(announcements.router)

# 消息中心接口
api_router.include_router(message_router)

# 二次鉴权接口
api_router.include_router(verification.router)

# 数据看板接口
api_router.include_router(dashboard.router)

# 反馈与建议接口
api_router.include_router(feedback.router)