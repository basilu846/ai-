# AI学院工作室管理系统

基于 AI学院工作室管理系统需求文档 开发的管理系统。

## 项目简介

本系统是一款面向校园内网的 B/S 架构工作室管理系统，为人工智能学院提供工作室、项目、成员的线上化管理。

### 核心特性

- **免登申请**：学生无需预先拥有账号，可直接浏览工作室并提交加入申请
- **动态建号**：教师审核通过申请时，系统自动使用学号生成账号（默认密码为学号后6位）
- **跨工作室机制**：学生可同时属于多个工作室
- **项目全生命周期管理**：项目创建、任务分配、进度跟踪、项目验收

## 技术栈

### 前端
- Vue 3 + Composition API
- Vite
- Pinia (状态管理)
- Vue Router
- Element Plus (UI组件库)
- TypeScript

### 后端
- Python FastAPI
- SQLAlchemy (ORM)
- Pydantic (数据验证)
- MySQL 8.0
- JWT (认证)

## 项目结构

```
jxgf/
├── backend/                     # 后端项目
│   ├── app/
│   │   ├── api/v1/            # API路由
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── public.py      # 公共接口
│   │   │   ├── studios.py     # 工作室接口
│   │   │   ├── projects.py    # 项目接口
│   │   │   ├── tasks.py       # 任务接口
│   │   │   └── users.py       # 用户管理接口
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 应用配置
│   │   │   ├── database.py    # 数据库连接
│   │   │   ├── security.py    # JWT/密码工具
│   │   │   └── dependencies.py # 依赖注入
│   │   ├── crud/              # 数据库CRUD操作
│   │   ├── models/            # SQLAlchemy模型
│   │   ├── schemas/           # Pydantic模型
│   │   └── services/          # 业务逻辑层
│   ├── database/
│   │   └── init.sql           # 数据库初始化脚本
│   ├── requirements.txt
│   └── main.py                # FastAPI入口
│
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/               # API请求封装
│   │   ├── layouts/           # 布局组件
│   │   ├── router/            # 路由配置
│   │   ├── stores/            # Pinia状态管理
│   │   ├── views/             # 页面组件
│   │   │   ├── public/        # 公共页面
│   │   │   ├── admin/         # 管理员页面
│   │   │   ├── teacher/       # 教师页面
│   │   │   └── student/       # 学生页面
│   │   ├── App.vue
│   │   └── main.ts
│   └── package.json
│
├── database/
│   └── init.sql               # 数据库初始化SQL
│
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0

### 1. 初始化数据库

```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source database/init.sql
```

### 2. 后端服务

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端服务启动后访问: http://localhost:8000/docs

### 3. 前端服务

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务启动后访问: http://localhost:3000

## 默认账号

| 角色 | 学号/工号 | 密码 | 说明 |
|------|----------|------|------|
| 管理员 | admin001 | admin123 | 系统管理员 |
| 教师 | T2020001 | teacher123 | 工作室负责人 |
| 学生 | 2023010101 | 123456 | 学号后6位 |

## 功能模块

### 管理员功能
- 用户管理（创建/编辑/删除用户）
- 系统数据看板

### 教师功能
- 工作室管理
- 申请审核（通过/拒绝学生申请）
- 项目创建与管理
- 任务分配
- 进度监控

### 学生功能
- 浏览工作室大厅
- 申请加入工作室
- 查看我的工作室
- 查看项目详情
- 更新任务状态

## API接口

### 认证接口
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/v1/auth/login | POST | 用户登录 |
| /api/v1/auth/password | PUT | 修改密码 |
| /api/v1/auth/me | GET | 获取当前用户信息 |

### 公共接口
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/v1/public/studios | GET | 获取工作室列表 |
| /api/v1/public/studios/{id} | GET | 获取工作室详情 |
| /api/v1/public/studios/{id}/apply | POST | 申请加入工作室 |

### 项目接口
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/v1/projects | GET | 获取项目列表 |
| /api/v1/projects | POST | 创建项目 |
| /api/v1/projects/{id} | GET | 获取项目详情 |
| /api/v1/projects/{id}/tasks | GET/POST | 获取/创建任务 |
| /api/v1/tasks/{id}/status | PATCH | 更新任务状态 |

## 数据库设计

### 主要数据表

1. **users** - 用户表（统一存储管理员/教师/学生）
2. **studios** - 工作室表
3. **studio_members** - 工作室成员关系表
4. **projects** - 项目表
5. **project_members** - 项目成员关系表
6. **tasks** - 任务表

## 开发说明

### 前端开发

```bash
# 代码检查
npm run build

# 预览构建结果
npm run preview
```

### 后端开发

```bash
# 代码格式化
# 使用 black 或 autopep8

# 运行测试
# pytest
```

## 部署说明

### Nginx配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 生产环境

```bash
# 后端
cd backend
pip install -r requirements.txt
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

# 前端
cd frontend
npm run build
```

## 文档

详细需求文档：
- `需求文档.md`
- `ai学院工作室管理系统prd文档.md`

## 许可证

MIT License
