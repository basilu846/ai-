"""
AI学院工作室管理系统 - FastAPI入口
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.v1 import api_router
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.models import User, Studio, StudioMember, Project, ProjectMember, Task
from app.core.security import get_password_hash


# 创建数据库表
Base.metadata.create_all(bind=engine)


# 初始化默认数据
def init_default_data():
    """初始化默认管理员和教师账号"""
    db = SessionLocal()
    try:
        # 检查是否已有数据
        if db.query(User).count() > 0:
            return

        # 创建管理员
        admin = User(
            student_id="admin001",
            password=get_password_hash("admin123"),
            name="系统管理员",
            role="admin",
            is_password_changed=True,
            is_active=True
        )
        db.add(admin)

        # 创建教师
        teacher = User(
            student_id="T2020001",
            password=get_password_hash("teacher123"),
            name="张老师",
            role="teacher",
            major="人工智能",
            is_password_changed=True,
            is_active=True
        )
        db.add(teacher)
        db.flush()  # 获取teacher.id

        # 创建工作室
        studio = Studio(
            name="AI创新工作室",
            major="人工智能",
            teacher_id=teacher.id,
            description="专注于人工智能技术研究与应用创新",
            status="active"
        )
        db.add(studio)

        # 创建测试学生
        student = User(
            student_id="2023010101",
            password=get_password_hash("123456"),
            name="李同学",
            role="student",
            major="人工智能",
            is_password_changed=False,
            is_active=True
        )
        db.add(student)

        db.commit()
        print("✅ 默认数据初始化完成")
    except Exception as e:
        db.rollback()
        print(f"❌ 默认数据初始化失败: {e}")
    finally:
        db.close()


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## AI学院工作室管理系统

### 功能模块

- **认证模块**：用户登录、密码修改、JWT Token认证
- **工作室模块**：工作室浏览、申请加入、成员管理
- **项目模块**：项目创建、成员分配、进度跟踪
- **任务模块**：任务创建、状态更新、进度重算

### 角色说明

- **管理员**：系统管理、用户管理、工作室管理
- **教师**：工作室管理、申请审核、项目管理、任务分配
- **学生**：浏览工作室、申请加入、查看项目、更新任务状态
    """,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "detail": str(exc) if settings.DEBUG else None
        }
    )


# 注册路由
app.include_router(api_router)


# 启动事件：初始化数据
@app.on_event("startup")
def on_startup():
    init_default_data()


# 健康检查
@app.get("/health", tags=["健康检查"])
def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": settings.APP_NAME}


# 根路径
@app.get("/", tags=["首页"])
def root():
    """API根路径"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": "/docs",
        "version": settings.APP_VERSION
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
