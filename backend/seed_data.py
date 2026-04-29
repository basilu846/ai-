"""
数据填充脚本 - 为AI工作室管理系统生成测试数据
"""
import sys
sys.path.insert(0, '.')

from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.models.user import User
from app.models.studio import Studio
from app.models.studio_member import StudioMember
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.achievement import Achievement
from app.models.equipment import Equipment
from app.models.competition import Competition


def get_or_create_user(db: Session, student_id: str, **kwargs):
    """获取或创建用户"""
    user = db.query(User).filter(User.student_id == student_id).first()
    if user:
        return user
    user = User(student_id=student_id, **kwargs)
    db.add(user)
    db.flush()
    return user

def create_users(db: Session):
    """创建用户数据"""
    users = []
    
    # 1. 管理员
    admin = get_or_create_user(
        db, "admin001",
        password=get_password_hash("admin123"),
        name="系统管理员",
        role="admin",
        major="系统管理",
        phone="13800000001",
        email="admin@aistudio.com",
        is_password_changed=True,
        is_active=True
    )
    users.append(admin)
    
    # 2. 教师数据（10位教师，涵盖不同专业）
    teachers_data = [
        ("T2021001", "张明华", "人工智能", "13800110001", "zhangmh@aistudio.com"),
        ("T2021002", "李晓峰", "软件工程", "13800110002", "lixf@aistudio.com"),
        ("T2021003", "王建国", "数据科学", "13800110003", "wangjg@aistudio.com"),
        ("T2021004", "陈思远", "网络安全", "13800110004", "chensy@aistudio.com"),
        ("T2021005", "刘雅琴", "云计算", "13800110005", "liuyq@aistudio.com"),
        ("T2021006", "赵文博", "人工智能", "13800110006", "zhaowb@aistudio.com"),
        ("T2021007", "孙晓燕", "软件工程", "13800110007", "sunxy@aistudio.com"),
        ("T2021008", "周海涛", "数据科学", "13800110008", "zhouht@aistudio.com"),
        ("T2021009", "吴丽娜", "网络安全", "13800110009", "wulina@aistudio.com"),
        ("T2021010", "郑志强", "云计算", "13800110010", "zhengqz@aistudio.com"),
    ]
    
    teachers = []
    for student_id, name, major, phone, email in teachers_data:
        teacher = get_or_create_user(
            db, student_id,
            password=get_password_hash("teacher123"),
            name=name,
            role="teacher",
            major=major,
            phone=phone,
            email=email,
            is_password_changed=True,
            is_active=True
        )
        teachers.append(teacher)
    
    # 3. 学生数据（50位学生）
    students_data = [
        # 人工智能专业
        ("2021001001", "陈浩宇", "人工智能", "13900010001", "chenhy@student.com"),
        ("2021001002", "林小雨", "人工智能", "13900010002", "linxy@student.com"),
        ("2021001003", "黄志强", "人工智能", "13900010003", "huangzq@student.com"),
        ("2021001004", "周婷婷", "人工智能", "13900010004", "zhoutt@student.com"),
        ("2021001005", "吴俊杰", "人工智能", "13900010005", "wujj@student.com"),
        ("2021001006", "徐晓雯", "人工智能", "13900010006", "xuxw@student.com"),
        ("2021001007", "朱明亮", "人工智能", "13900010007", "zhuml@student.com"),
        ("2021001008", "马丽娜", "人工智能", "13900010008", "malina@student.com"),
        ("2021001009", "胡建平", "人工智能", "13900010009", "hujp@student.com"),
        ("2021001010", "郭雪梅", "人工智能", "13900010010", "guoxm@student.com"),
        
        # 软件工程专业
        ("2021002001", "何伟", "软件工程", "13900020001", "hewei@student.com"),
        ("2021002002", "高丽华", "软件工程", "13900020002", "gaolh@student.com"),
        ("2021002003", "罗军", "软件工程", "13900020003", "luojun@student.com"),
        ("2021002004", "梁芳", "软件工程", "13900020004", "liangfang@student.com"),
        ("2021002005", "宋波", "软件工程", "13900020005", "songbo@student.com"),
        ("2021002006", "唐静", "软件工程", "13900020006", "tangjing@student.com"),
        ("2021002007", "许鹏", "软件工程", "13900020007", "xupeng@student.com"),
        ("2021002008", "邓晓燕", "软件工程", "13900020008", "dengxy@student.com"),
        ("2021002009", "冯磊", "软件工程", "13900020009", "fenglei@student.com"),
        ("2021002010", "程慧", "软件工程", "13900020010", "chenghui@student.com"),
        
        # 数据科学专业
        ("2021003001", "曹阳", "数据科学", "13900030001", "caoyang@student.com"),
        ("2021003002", "袁丽", "数据科学", "13900030002", "yuanli@student.com"),
        ("2021003003", "蒋文", "数据科学", "13900030003", "jiangwen@student.com"),
        ("2021003004", "沈洁", "数据科学", "13900030004", "shenjie@student.com"),
        ("2021003005", "韩冰", "数据科学", "13900030005", "hanbing@student.com"),
        ("2021003006", "杨帆", "数据科学", "13900030006", "yangfan@student.com"),
        ("2021003007", "秦悦", "数据科学", "13900030007", "qinyue@student.com"),
        ("2021003008", "钱坤", "数据科学", "13900030008", "qiankun@student.com"),
        ("2021003009", "孔雪", "数据科学", "13900030009", "kongxue@student.com"),
        ("2021003010", "白磊", "数据科学", "13900030010", "bailei@student.com"),
        
        # 网络安全专业
        ("2021004001", "江涛", "网络安全", "13900040001", "jiangtao@student.com"),
        ("2021004002", "孟琳", "网络安全", "13900040002", "menglin@student.com"),
        ("2021004003", "龙飞", "网络安全", "13900040003", "longfei@student.com"),
        ("2021004004", "万敏", "网络安全", "13900040004", "wanmin@student.com"),
        ("2021004005", "段鹏", "网络安全", "13900040005", "duanpeng@student.com"),
        ("2021004006", "雷蕾", "网络安全", "13900040006", "leilei@student.com"),
        ("2021004007", "史强", "网络安全", "13900040007", "shiqiang@student.com"),
        ("2021004008", "贺娜", "网络安全", "13900040008", "hena@student.com"),
        ("2021004009", "文俊", "网络安全", "13900040009", "wenjun@student.com"),
        ("2021004010", "安雅", "网络安全", "13900040010", "anya@student.com"),
        
        # 云计算专业
        ("2021005001", "易晨", "云计算", "13900050001", "yichen@student.com"),
        ("2021005002", "齐悦", "云计算", "13900050002", "qiyue@student.com"),
        ("2021005003", "倪伟", "云计算", "13900050003", "niwei@student.com"),
        ("2021005004", "康敏", "云计算", "13900050004", "kangmin@student.com"),
        ("2021005005", "施洋", "云计算", "13900050005", "shiyang@student.com"),
        ("2021005006", "牛丽", "云计算", "13900050006", "niuli@student.com"),
        ("2021005007", "时雨", "云计算", "13900050007", "shiyu@student.com"),
        ("2021005008", "柳青", "云计算", "13900050008", "liuqing@student.com"),
        ("2021005009", "岳峰", "云计算", "13900050009", "yuefeng@student.com"),
        ("2021005010", "常红", "云计算", "13900050010", "changhong@student.com"),
    ]
    
    students = []
    for student_id, name, major, phone, email in students_data:
        student = get_or_create_user(
            db, student_id,
            password=get_password_hash("student123"),
            name=name,
            role="student",
            major=major,
            phone=phone,
            email=email,
            is_password_changed=True,
            is_active=True
        )
        students.append(student)
    print(f"[OK] 创建了 1 位管理员、{len(teachers)} 位教师、{len(students)} 位学生")
    return admin, teachers, students


def get_or_create_studio(db: Session, name: str, **kwargs):
    """获取或创建工作室"""
    studio = db.query(Studio).filter(Studio.name == name).first()
    if studio:
        return studio
    studio = Studio(name=name, **kwargs)
    db.add(studio)
    db.flush()
    return studio

def create_studios(db: Session, teachers: list):
    """创建工作室数据"""
    studios_data = [
        ("AI创新工作室", "人工智能", teachers[0].id, 
         "专注于人工智能前沿技术研究与应用，包括机器学习、深度学习、计算机视觉、自然语言处理等方向。"),
        ("智能算法实验室", "人工智能", teachers[5].id,
         "致力于智能算法的研究与优化，涵盖推荐系统、强化学习、遗传算法等领域。"),
        ("全栈开发工作室", "软件工程", teachers[1].id,
         "培养全栈开发人才，涉及前后端开发、移动应用、微服务架构等技术栈。"),
        ("移动应用创新室", "软件工程", teachers[6].id,
         "专注于移动应用开发，包括iOS、Android及跨平台应用开发技术。"),
        ("大数据研究中心", "数据科学", teachers[2].id,
         "研究大数据处理技术、数据挖掘、商业智能分析等领域。"),
        ("数据可视化实验室", "数据科学", teachers[7].id,
         "专注于数据可视化技术、交互式数据分析、可视化算法研究。"),
        ("网络安全攻防室", "网络安全", teachers[3].id,
         "研究网络安全攻防技术、渗透测试、安全审计、密码学应用等。"),
        ("信息安全实验室", "网络安全", teachers[8].id,
         "专注于信息安全管理、合规审计、风险评估、安全架构设计。"),
        ("云计算与DevOps室", "云计算", teachers[4].id,
         "研究云计算技术、容器化、DevOps实践、云原生应用开发。"),
        ("边缘计算实验室", "云计算", teachers[9].id,
         "专注于边缘计算、物联网、5G应用、分布式系统等前沿技术。"),
    ]
    
    studios = []
    for name, major, teacher_id, description in studios_data:
        studio = get_or_create_studio(
            db, name,
            major=major,
            teacher_id=teacher_id,
            description=description,
            status="active"
        )
        studios.append(studio)
    
    new_count = sum(1 for s in studios if s.created_at and s.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新工作室，共 {len(studios)} 个")
    return studios


def get_or_create_studio_member(db: Session, studio_id: int, user_id: int, **kwargs):
    """获取或创建工作室成员"""
    member = db.query(StudioMember).filter(
        StudioMember.studio_id == studio_id,
        StudioMember.user_id == user_id
    ).first()
    if member:
        return member
    member = StudioMember(studio_id=studio_id, user_id=user_id, **kwargs)
    db.add(member)
    db.flush()
    return member

def create_studio_members(db: Session, studios: list, students: list):
    """创建工作室成员关系"""
    # 将学生分配到各个工作室（每个工作室5-8人）
    members = []
    student_idx = 0
    
    for studio in studios:
        # 每个工作室分配5-8个成员
        member_count = 5 + (student_idx % 4)  # 5-8人
        
        for _ in range(member_count):
            if student_idx >= len(students):
                break
            
            student = students[student_idx]
            
            # 创建已审核通过的成员关系
            member = get_or_create_studio_member(
                db, studio.id, student.id,
                student_id=student.student_id,
                name=student.name,
                status="approved",
                reviewed_at=datetime.now()
            )
            members.append(member)
            student_idx += 1
    
    new_count = sum(1 for m in members if hasattr(m, 'created_at') and m.created_at and m.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新工作室成员关系，共 {len(members)} 个")
    return members


def get_or_create_project(db: Session, name: str, studio_id: int, **kwargs):
    """获取或创建项目"""
    project = db.query(Project).filter(Project.name == name, Project.studio_id == studio_id).first()
    if project:
        return project
    project = Project(name=name, studio_id=studio_id, **kwargs)
    db.add(project)
    db.flush()
    return project

def create_projects(db: Session, studios: list, teachers: list, students: list):
    """创建项目数据"""
    projects_data = [
        # AI创新工作室项目
        ("基于深度学习的图像识别系统", "self_research", 0, 0,
         "开发一套基于CNN的图像识别系统，支持多种物体分类与检测。", 
         "ongoing", 65, date(2025, 3, 1), date(2025, 6, 30)),
        ("智能聊天机器人", "self_research", 0, 0,
         "基于大语言模型的智能对话系统，支持多轮对话和知识问答。",
         "ongoing", 40, date(2025, 4, 1), date(2025, 7, 31)),
        ("人脸识别考勤系统", "enterprise", 0, 0,
         "为企业开发的人脸识别考勤解决方案，支持活体检测。",
         "done", 100, date(2024, 9, 1), date(2024, 12, 31)),
        
        # 智能算法实验室项目
        ("推荐系统算法优化", "self_research", 1, 1,
         "研究协同过滤与深度学习的混合推荐算法。",
         "ongoing", 55, date(2025, 2, 15), date(2025, 8, 15)),
        ("遗传算法路径规划", "self_research", 1, 1,
         "应用遗传算法解决物流配送路径优化问题。",
         "not_started", 0, date(2025, 5, 1), date(2025, 8, 31)),
        
        # 全栈开发工作室项目
        ("电商平台后端重构", "enterprise", 2, 2,
         "使用微服务架构重构电商平台后端系统。",
         "ongoing", 70, date(2025, 1, 15), date(2025, 7, 15)),
        ("在线教育管理系统", "self_research", 2, 2,
         "开发面向高校的在线教学管理平台。",
         "ongoing", 45, date(2025, 3, 15), date(2025, 9, 15)),
        ("企业官网建站系统", "enterprise", 2, 2,
         "低代码企业官网快速建站平台开发。",
         "done", 100, date(2024, 10, 1), date(2025, 1, 31)),
        
        # 移动应用创新室项目
        ("校园二手交易平台APP", "self_research", 3, 3,
         "面向大学生的校园二手物品交易移动应用。",
         "ongoing", 60, date(2025, 3, 1), date(2025, 8, 31)),
        ("健身追踪应用", "self_research", 3, 3,
         "记录运动数据、制定健身计划的健康管理APP。",
         "not_started", 0, date(2025, 5, 1), date(2025, 10, 31)),
        
        # 大数据研究中心项目
        ( "电商用户行为分析平台", "enterprise", 4, 4,
         "基于用户行为数据的分析与可视化平台。",
         "ongoing", 50, date(2025, 2, 1), date(2025, 8, 1)),
        ("疫情数据可视化系统", "self_research", 4, 4,
         "实时疫情数据监测与可视化展示系统。",
         "archived", 100, date(2023, 1, 1), date(2023, 6, 30)),
        
        # 数据可视化实验室项目
        ("3D数据可视化引擎", "self_research", 5, 5,
         "基于WebGL的3D数据可视化组件库开发。",
         "ongoing", 35, date(2025, 4, 1), date(2025, 10, 1)),
        ("实时数据大屏系统", "enterprise", 5, 5,
         "企业运营数据实时展示大屏解决方案。",
         "ongoing", 75, date(2025, 1, 1), date(2025, 6, 30)),
        
        # 网络安全攻防室项目
        ("Web漏洞扫描工具", "self_research", 6, 6,
         "自动化Web应用安全漏洞扫描与报告生成工具。",
         "ongoing", 55, date(2025, 3, 1), date(2025, 9, 1)),
        ("企业安全评估服务", "enterprise", 6, 6,
         "为企业提供全方位网络安全评估与整改建议。",
         "done", 100, date(2024, 8, 1), date(2024, 12, 31)),
        
        # 信息安全实验室项目
        ("密码学教学实验平台", "self_research", 7, 7,
         "交互式密码学算法学习与实验平台。",
         "ongoing", 40, date(2025, 4, 15), date(2025, 10, 15)),
        
        # 云计算与DevOps室项目
        ("容器化部署平台", "self_research", 8, 8,
         "基于Kubernetes的自动化容器部署与管理平台。",
         "ongoing", 80, date(2024, 12, 1), date(2025, 6, 30)),
        ("云原生监控系统", "enterprise", 8, 8,
         "企业级云原生应用监控与告警系统。",
         "ongoing", 60, date(2025, 2, 1), date(2025, 8, 1)),
        
        # 边缘计算实验室项目
        ("智能家居边缘网关", "self_research", 9, 9,
         "支持多协议接入的智能家居边缘计算网关。",
         "ongoing", 45, date(2025, 3, 15), date(2025, 9, 15)),
        ("工业设备预测维护系统", "enterprise", 9, 9,
         "基于边缘计算的工业设备故障预测与维护系统。",
         "not_started", 0, date(2025, 6, 1), date(2025, 12, 31)),
    ]
    
    projects = []
    student_idx = 0
    
    for name, proj_type, studio_idx, teacher_idx, description, status, progress, start_date, end_date in projects_data:
        # 为每个项目找一个学生负责人
        leader = students[student_idx % len(students)]
        
        # 确定实际结束日期
        actual_end = None
        if status == "done":
            actual_end = end_date
        
        project = get_or_create_project(
            db, name, studios[studio_idx].id,
            type=proj_type,
            leader_id=leader.id,
            description=description,
            status=status,
            progress=progress,
            start_date=start_date,
            end_date=end_date,
            actual_end_date=actual_end,
            created_by=teachers[teacher_idx].id
        )
        projects.append(project)
        student_idx += 1
    
    new_count = sum(1 for p in projects if p.created_at and p.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新项目，共 {len(projects)} 个")
    return projects


def get_or_create_project_member(db: Session, project_id: int, user_id: int, **kwargs):
    """获取或创建项目成员"""
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    ).first()
    if member:
        return member
    member = ProjectMember(project_id=project_id, user_id=user_id, **kwargs)
    db.add(member)
    db.flush()
    return member

def create_project_members(db: Session, projects: list, students: list):
    """创建项目成员关系"""
    members = []
    student_idx = 0
    
    for project in projects:
        # 每个项目3-5个成员
        member_count = 3 + (project.id % 3)
        
        for i in range(member_count):
            if student_idx >= len(students):
                student_idx = 0
            
            student = students[student_idx]
            
            # 项目负责人
            if i == 0:
                role = "leader"
            else:
                role = "member"
            
            member = get_or_create_project_member(
                db, project.id, student.id,
                role=role
            )
            members.append(member)
            student_idx += 1
    
    new_count = sum(1 for m in members if hasattr(m, 'created_at') and m.created_at and m.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新项目成员关系，共 {len(members)} 个")
    return members


def get_or_create_task(db: Session, title: str, project_id: int, **kwargs):
    """获取或创建任务"""
    task = db.query(Task).filter(Task.title == title, Task.project_id == project_id).first()
    if task:
        return task
    task = Task(title=title, project_id=project_id, **kwargs)
    db.add(task)
    db.flush()
    return task

def create_tasks(db: Session, projects: list, students: list):
    """创建任务数据"""
    task_templates = [
        ("需求分析与文档编写", "high", "pending"),
        ("系统架构设计", "high", "in_progress"),
        ("数据库设计与建模", "high", "done"),
        ("前端界面开发", "medium", "in_progress"),
        ("后端API开发", "medium", "in_progress"),
        ("单元测试编写", "medium", "pending"),
        ("集成测试", "medium", "pending"),
        ("代码审查与优化", "low", "pending"),
        ("部署配置", "high", "pending"),
        ("用户手册编写", "low", "pending"),
    ]
    
    tasks = []
    task_idx = 0
    
    for project in projects:
        # 每个项目创建4-8个任务
        task_count = 4 + (project.id % 5)
        
        for i in range(task_count):
            template = task_templates[task_idx % len(task_templates)]
            title_suffix, priority, status = template
            title = f"{project.name} - {title_suffix}"
            
            # 随机指派给一个项目成员
            assignee = students[task_idx % len(students)]
            
            # 计算截止日期（项目结束前）
            due_date = project.end_date - timedelta(days=7 * (task_count - i))
            
            # 已完成的任务
            completed_at = None
            if status == "done":
                completed_at = datetime.now() - timedelta(days=task_idx % 30)
            
            task = get_or_create_task(
                db, title, project.id,
                description=f"完成{title_suffix}相关的工作内容",
                assignee_id=assignee.id,
                priority=priority,
                status=status,
                due_date=due_date,
                completed_at=completed_at,
                created_by=project.created_by
            )
            tasks.append(task)
            task_idx += 1
    
    new_count = sum(1 for t in tasks if hasattr(t, 'created_at') and t.created_at and t.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新任务，共 {len(tasks)} 个")
    return tasks


def get_or_create_achievement(db: Session, title: str, studio_id: int, **kwargs):
    """获取或创建成果"""
    achievement = db.query(Achievement).filter(Achievement.title == title, Achievement.studio_id == studio_id).first()
    if achievement:
        return achievement
    achievement = Achievement(title=title, studio_id=studio_id, **kwargs)
    db.add(achievement)
    db.flush()
    return achievement

def create_achievements(db: Session, studios: list, students: list):
    """创建成果展示数据"""
    achievements_data = [
        ("competition", "2024年全国大学生AI创新大赛一等奖", 0, 0, "团队在全国AI大赛中荣获一等奖", "国家级一等奖"),
        ("competition", "省级软件设计大赛金奖", 2, 5, "全栈开发工作室团队获得省级金奖", "省级金奖"),
        ("paper", "基于深度学习的图像识别算法研究", 0, 1, "发表在《计算机学报》2024年第3期", "核心期刊"),
        ("patent", "一种智能推荐系统的实现方法", 1, 2, "已获得国家发明专利授权", "发明专利"),
        ("project", "校企合作项目-智能客服系统", 0, 0, "与某科技公司合作开发的智能客服系统", "成功交付"),
        ("competition", "网络安全CTF竞赛三等奖", 6, 25, "团队在全国CTF竞赛中获得佳绩", "国家级三等奖"),
    ]
    
    achievements = []
    for idx, (category, title, studio_idx, student_idx, description, result) in enumerate(achievements_data):
        studio_id = studios[studio_idx].id if studio_idx < len(studios) else studios[0].id
        created_by = students[student_idx].id if student_idx < len(students) else students[0].id
        
        achievement = get_or_create_achievement(
            db, title, studio_id,
            category=category,
            description=description,
            result=result,
            created_by=created_by,
            status="published",
            author_names="团队成员",
            author_ids=str(created_by)
        )
        achievements.append(achievement)
    
    new_count = sum(1 for a in achievements if hasattr(a, 'created_at') and a.created_at and a.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新成果展示，共 {len(achievements)} 个")
    return achievements


def get_or_create_equipment(db: Session, name: str, studio_id: int, **kwargs):
    """获取或创建设备"""
    equipment = db.query(Equipment).filter(Equipment.name == name, Equipment.studio_id == studio_id).first()
    if equipment:
        return equipment
    equipment = Equipment(name=name, studio_id=studio_id, **kwargs)
    db.add(equipment)
    db.flush()
    return equipment

def create_equipment(db: Session, studios: list, teachers: list):
    """创建设备数据"""
    # 映射设备类型到category枚举
    type_mapping = {
        "服务器": "computer",
        "工作站": "computer",
        "开发机": "computer",
        "移动设备": "other",
        "安全设备": "experimental",
        "边缘设备": "experimental",
        "制造设备": "experimental",
    }
    
    # 映射状态
    status_mapping = {
        "active": "available",
        "maintenance": "maintenance",
    }
    
    equipment_data = [
        ("高性能GPU服务器", "NVIDIA A100 40GB", "服务器", "active", "机房A-01", studios[0].id),
        ("深度学习工作站", "RTX 4090 24GB", "工作站", "active", "机房A-02", studios[0].id),
        ("iMac开发机", "M3 Max 36GB", "开发机", "active", "机房B-01", studios[2].id),
        ("测试手机-iPhone", "iPhone 15 Pro", "移动设备", "active", "实验室C", studios[3].id),
        ("测试手机-Android", "Samsung S24 Ultra", "移动设备", "active", "实验室C", studios[3].id),
        ("大数据服务器集群", "10节点Hadoop集群", "服务器", "active", "机房D", studios[4].id),
        ("网络攻防实验设备", "专用渗透测试设备", "安全设备", "active", "安全实验室", studios[6].id),
        ("云服务器集群", "Kubernetes集群", "服务器", "active", "云平台", studios[8].id),
        ("边缘计算设备", "NVIDIA Jetson AGX", "边缘设备", "active", "边缘实验室", studios[9].id),
        ("3D打印机", "创想三维", "制造设备", "maintenance", "制造区", studios[9].id),
    ]
    
    equipments = []
    for idx, (name, model, type_, status, location, studio_id) in enumerate(equipment_data):
        equipment = get_or_create_equipment(
            db, name, studio_id,
            model=model,
            category=type_mapping.get(type_, "other"),
            status=status_mapping.get(status, "available"),
            location=location,
            purchase_date=datetime(2023, 9, 1),
            created_by=teachers[idx % len(teachers)].id
        )
        equipments.append(equipment)
    
    new_count = sum(1 for e in equipments if hasattr(e, 'created_at') and e.created_at and e.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新设备，共 {len(equipments)} 个")
    return equipments


def get_or_create_competition(db: Session, name: str, **kwargs):
    """获取或创建竞赛"""
    competition = db.query(Competition).filter(Competition.name == name).first()
    if competition:
        return competition
    competition = Competition(name=name, **kwargs)
    db.add(competition)
    db.flush()
    return competition

def create_competitions(db: Session, studios: list, teachers: list):
    """创建竞赛数据"""
    # 级别映射
    level_mapping = {
        "国家级": "national",
        "省级": "provincial",
        "市级": "city",
        "校级": "school",
    }
    
    # 状态映射
    status_mapping = {
        "报名中": "registration",
        "进行中": "ongoing",
        "已结束": "completed",
    }
    
    competitions_data = [
        ("2025年全国大学生人工智能创新大赛", 
         "面向全国的AI创新应用大赛，鼓励学生利用AI技术解决实际问题",
         "国家级", "教育部高等教育司", datetime(2025, 5, 1), datetime(2025, 8, 31),
         "报名中", studios[0].id, 0),
        
        ("蓝桥杯软件设计大赛", 
         "全国软件和信息技术专业人才大赛",
         "国家级", "工业和信息化部", datetime(2025, 3, 1), datetime(2025, 4, 30),
         "进行中", studios[2].id, 1),
        
        ("全国大学生网络安全竞赛", 
         "CTF夺旗赛与渗透测试比赛",
         "国家级", "中国网络空间安全协会", datetime(2025, 6, 1), datetime(2025, 9, 30),
         "报名中", studios[6].id, 2),
        
        ("大学生创新创业大赛", 
         "鼓励学生开展创新创业实践",
         "省级", "省教育厅", datetime(2025, 4, 1), datetime(2025, 7, 31),
         "进行中", studios[4].id, 3),
        
        ("云计算技术与应用大赛", 
         "考察云计算架构设计与应用开发能力",
         "省级", "省云计算产业联盟", datetime(2025, 7, 1), datetime(2025, 10, 31),
         "报名中", studios[8].id, 4),
    ]
    
    competitions = []
    for (name, description, level, organizer, 
         start_date, end_date, status, studio_id, teacher_idx) in competitions_data:
        competition = get_or_create_competition(
            db, name,
            description=description,
            level=level_mapping.get(level, "school"),
            organizer=organizer,
            contest_time=start_date,
            registration_deadline=start_date - timedelta(days=30),
            status=status_mapping.get(status, "registration"),
            studio_id=studio_id,
            created_by=teachers[teacher_idx % len(teachers)].id
        )
        competitions.append(competition)
    
    new_count = sum(1 for c in competitions if hasattr(c, 'created_at') and c.created_at and c.created_at > datetime.now() - timedelta(seconds=5))
    print(f"[OK] 创建了 {new_count} 个新竞赛，共 {len(competitions)} 个")
    return competitions


def main():
    """主函数"""
    print("=" * 60)
    print("AI工作室管理系统 - 数据填充脚本")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        # 清空现有数据（可选，谨慎使用）
        # 注意：生产环境请注释掉以下代码
        print("\n[WARN]  警告：如需清空现有数据，请手动执行")
        print("-" * 60)
        
        # 创建数据
        admin, teachers, students = create_users(db)
        studios = create_studios(db, teachers)
        studio_members = create_studio_members(db, studios, students)
        projects = create_projects(db, studios, teachers, students)
        project_members = create_project_members(db, projects, students)
        tasks = create_tasks(db, projects, students)
        achievements = create_achievements(db, studios, students)
        equipments = create_equipment(db, studios, teachers)
        competitions = create_competitions(db, studios, teachers)
        
        db.commit()
        print("\n" + "=" * 60)
        print("[OK] 数据填充完成！")
        print("=" * 60)
        print("\n登录信息：")
        print(f"  管理员: admin001 / admin123")
        print(f"  教师: T2021001-T2021010 / teacher123")
        print(f"  学生: 2021001001-2021005010 / student123")
        
    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
