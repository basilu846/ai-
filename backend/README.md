# AI学院工作室管理系统 - 后端

## 环境要求

- Python 3.10+
- MySQL 8.0

## 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

## 数据库配置

编辑 `app/core/config.py` 中的数据库配置，或设置环境变量：

```bash
# 环境变量方式
export DATABASE_URL="mysql+pymysql://username:password@localhost:3306/studio_management"
```

## 初始化数据库

```bash
mysql -u root -p < ../database/init.sql
```

## 运行服务

```bash
# 开发模式
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 默认账号

| 角色 | 学号/工号 | 密码 |
|------|----------|------|
| 管理员 | admin001 | admin123 |
| 教师 | T2020001 | teacher123 |
| 学生 | 2023010101 | 123456 |
