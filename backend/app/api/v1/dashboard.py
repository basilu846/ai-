"""
数据看板API路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from app.models.studio import Studio
from app.models.studio_member import StudioMember
from app.models.project import Project
from app.models.recruitment import Recruitment, RecruitmentApplicant
from app.models.attendance import Attendance
from app.schemas.common import ResponseModel

router = APIRouter(prefix="/dashboard", tags=["数据看板"])


@router.get("/stats", response_model=ResponseModel)
def get_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取看板统计数据"""
    # 用户总数
    total_users = db.query(func.count(User.id)).scalar() or 0

    # 工作室总数
    total_studios = db.query(func.count(Studio.id)).scalar() or 0

    # 项目总数
    total_projects = db.query(func.count(Project.id)).scalar() or 0

    # 竞赛总数
    from app.models.competition import Competition
    total_competitions = db.query(func.count(Competition.id)).scalar() or 0

    # 今日考勤人数
    today = datetime.now().date()
    today_attendances = db.query(func.count(func.distinct(Attendance.user_id))).filter(
        func.date(Attendance.date) == today
    ).scalar() or 0

    # 待审核申请
    pending_applications = db.query(func.count(StudioMember.id)).filter(
        StudioMember.status == "pending"
    ).scalar() or 0

    # 招新报名人数
    recruitment_applicants = db.query(func.count(RecruitmentApplicant.id)).filter(
        RecruitmentApplicant.status == "pending"
    ).scalar() or 0

    return ResponseModel(data={
        "total_users": total_users,
        "total_studios": total_studios,
        "total_projects": total_projects,
        "total_competitions": total_competitions,
        "today_attendances": today_attendances,
        "pending_applications": pending_applications,
        "recruitment_applicants": recruitment_applicants
    })


@router.get("/project-progress", response_model=ResponseModel)
def get_project_progress(
    studio_id: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取项目进度分布"""
    query = db.query(Project)

    if studio_id:
        query = query.filter(Project.studio_id == studio_id)

    projects = query.all()

    # 统计各状态数量
    status_count = {
        "not_started": 0,
        "ongoing": 0,
        "done": 0,
        "archived": 0
    }

    for p in projects:
        if p.status in status_count:
            status_count[p.status] += 1

    status_text = {
        "not_started": "未开始",
        "ongoing": "进行中",
        "done": "已完成",
        "archived": "已归档"
    }

    data = [
        {"value": status_count["not_started"], "name": "未开始", "itemStyle": {"color": "#909399"}},
        {"value": status_count["ongoing"], "name": "进行中", "itemStyle": {"color": "#409eff"}},
        {"value": status_count["done"], "name": "已完成", "itemStyle": {"color": "#67c23a"}},
        {"value": status_count["archived"], "name": "已归档", "itemStyle": {"color": "#e6a23c"}}
    ]

    return ResponseModel(data=data)


@router.get("/attendance", response_model=ResponseModel)
def get_attendance_stats(
    studio_id: int = Query(None),
    year: int = Query(None),
    month: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考勤统计数据"""
    # 默认当前月份
    if not year:
        year = datetime.now().year
    if not month:
        month = datetime.now().month

    query = db.query(Attendance)

    if studio_id:
        query = query.filter(Attendance.studio_id == studio_id)

    # 统计本周每天的考勤
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())

    attendance_data = []
    days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    for i in range(7):
        day = week_start + timedelta(days=i)
        present = query.filter(
            func.date(Attendance.date) == day,
            Attendance.status == "present"
        ).count()

        late = query.filter(
            func.date(Attendance.date) == day,
            Attendance.status == "late"
        ).count()

        absent = query.filter(
            func.date(Attendance.date) == day,
            Attendance.status == "absent"
        ).count()

        attendance_data.append({
            "day": days[i],
            "present": present,
            "late": late,
            "absent": absent
        })

    return ResponseModel(data=attendance_data)


@router.get("/recruitment-trend", response_model=ResponseModel)
def get_recruitment_trend(
    year: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取招新趋势"""
    if not year:
        year = datetime.now().year

    # 统计每月报名人数
    monthly_data = []
    months = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]

    for month in range(1, 13):
        count = db.query(func.count(RecruitmentApplicant.id)).join(
            Recruitment, RecruitmentApplicant.recruitment_id == Recruitment.id
        ).filter(
            func.year(RecruitmentApplicant.created_at) == year,
            func.month(RecruitmentApplicant.created_at) == month
        ).scalar() or 0

        monthly_data.append({
            "month": months[month - 1],
            "count": count
        })

    return ResponseModel(data=monthly_data)


@router.get("/studio-activity", response_model=ResponseModel)
def get_studio_activity(
    studio_id: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工作室活跃度"""
    query = db.query(Studio)

    if studio_id:
        query = query.filter(Studio.id == studio_id)

    studios = query.all()

    data = []
    for s in studios:
        # 计算活跃度：基于本月考勤率和项目进度
        month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0)

        # 获取工作室成员数
        member_count = db.query(func.count(StudioMember.id)).filter(
            StudioMember.studio_id == s.id,
            StudioMember.status == "approved"
        ).scalar() or 1

        # 获取进行中的项目数
        ongoing_projects = db.query(func.count(Project.id)).filter(
            Project.studio_id == s.id,
            Project.status == "ongoing"
        ).scalar() or 0

        # 简单计算活跃度（实际可更复杂）
        activity = min(100, int((ongoing_projects * 20) + (member_count * 5)))

        data.append({
            "studio_name": s.name,
            "activity": activity,
            "member_count": member_count,
            "ongoing_projects": ongoing_projects
        })

    return ResponseModel(data=data)


@router.get("/project-gantt", response_model=ResponseModel)
def get_project_gantt(
    studio_id: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取项目甘特图数据"""
    query = db.query(Project)

    if studio_id:
        query = query.filter(Project.studio_id == studio_id)

    # 获取进行中的项目
    projects = query.filter(Project.status.in_(["ongoing", "not_started"])).limit(10).all()

    data = []
    for p in projects:
        start = p.start_date or datetime.now().date()
        end = p.end_date or (start + timedelta(days=30))

        data.append({
            "project_name": p.name,
            "studio_name": p.studio.name if p.studio else "",
            "start_date": start.isoformat() if hasattr(start, 'isoformat') else str(start),
            "end_date": end.isoformat() if hasattr(end, 'isoformat') else str(end),
            "progress": p.progress or 0,
            "status": p.status
        })

    return ResponseModel(data=data)