# 后端架构设计文档

**日期**: 2026-03-21
**项目**: 餐饮视觉工作台后端

## 1. 背景与目标

当前后端代码处于验证性开发阶段，需要重构为正式的生产级架构。主要目标：

- 模块化组织代码，便于维护和扩展
- 清晰的层次划分（API → Service → Repository）
- 提供完整的 API 文档
- 支持多端登录（Web、后续小程序）

## 2. 技术栈

| 组件 | 技术选择 | 说明 |
|------|----------|------|
| Web 框架 | FastAPI | 高性能异步框架，自带 OpenAPI |
| 数据库 | MySQL | 生产级关系数据库 |
| ORM | SQLAlchemy (async) | 异步数据库操作 |
| 迁移工具 | Alembic | SQLAlchemy 官方迁移工具 |
| 文档 | Swagger + ReDoc | 自动生成 API 文档 |
| 配置管理 | .env | 环境变量存储敏感配置 |
| 日志 | JSON 结构化日志 | 便于接入日志系统 |

## 3. 项目目录结构

```
backend/
├── app/
│   ├── api/                    # API 路由层
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── auth.py         # 认证接口
│   │       ├── users.py        # 用户管理接口
│   │       └── health.py       # 健康检查
│   │
│   ├── core/                   # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py           # 环境变量配置
│   │   ├── database.py         # 数据库连接
│   │   ├── security.py         # JWT/密码加密
│   │   └── logging.py          # 日志配置
│   │
│   ├── models/                 # SQLAlchemy 模型
│   │   ├── __init__.py
│   │   └── user.py             # 用户模型
│   │
│   ├── schemas/                 # Pydantic 请求/响应模型
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── user.py
│   │
│   ├── services/               # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   └── user_service.py
│   │
│   ├── repositories/           # 数据访问层
│   │   ├── __init__.py
│   │   └── user_repository.py
│   │
│   ├── utils/                  # 工具函数
│   │   ├── __init__.py
│   │   └── exceptions.py       # 自定义异常
│   │
│   └── main.py                 # FastAPI 入口
│
├── alembic/                    # 数据库迁移
│   ├── versions/
│   └── env.py
│
├── tests/                      # 单元测试
├── docs/                       # 文档
├── .env                        # 环境变量（不提交）
├── .env.example                # 环境变量示例
├── requirements.txt
└── alembic.ini
```

## 4. 层次职责

| 层级 | 职责 | 特点 |
|------|------|------|
| **api** | HTTP 请求处理、参数校验、路由定义 | 薄层，不含业务逻辑 |
| **schemas** | 请求/响应数据结构定义 | 使用 Pydantic |
| **services** | 业务逻辑、组合多个 repository | 可复用，被 api 调用 |
| **repositories** | 数据库 CRUD 操作 | 仅数据访问，不含业务逻辑 |
| **models** | SQLAlchemy 表模型定义 | 数据库表结构映射 |
| **core** | 配置、数据库连接、安全工具 | 被各层复用 |

## 5. 模块规划

### 5.1 用户模块
- 登录 / 注册
- 用户管理（CRUD）
- 权限管理

### 5.2 配置模块
- 系统配置管理

### 5.3 LLM 模块
- 大模型 API 调用封装

### 5.4 视觉模型模块
- 图像 AI 能力封装

### 5.5 向量模块
- 向量数据库调用封装

**注意**: 客户功能（菜品出图、视频、分享等）不在本阶段开发范围，待框架搭建完成后后续实现。

## 6. API 文档

- **Swagger UI**: `http://host:8001/docs`
- **ReDoc**: `http://host:8001/redoc`

## 7. 配置项 (.env)

```env
# 数据库
DATABASE_URL=mysql+aiomysql://user:password@localhost:3306/dbname

# JWT
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# 日志
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

## 8. 依赖包

```
fastapi
uvicorn[standard]
sqlalchemy[asyncio]
aiomysql
alembic
pydantic
pydantic-settings
python-jose[cryptography]
passlib[bcrypt]
python-multipart
python-dotenv
loguru
```
