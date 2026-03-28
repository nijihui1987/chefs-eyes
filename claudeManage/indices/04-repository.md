# 仓库结构

## 独立仓库

```
github.com/nijihui1987/
├── chef-eyes-frontend/     # Vue 前端
├── chef-eyes-backend/       # Python 后端
└── chef-eyes-shared/        # 共享类型（可选）
```

## 后端目录结构

```
chef-eyes-backend/
├── app/
│   ├── core/              # 核心层
│   │   ├── database/     # ORM
│   │   ├── plugin/       # 插件管理器
│   │   └── event/        # 事件总线
│   │
│   ├── foundation/        # 基础框架层
│   │   ├── user/         # 用户系统
│   │   │   ├── api/      # 路由
│   │   │   ├── service/  # 业务
│   │   │   ├── model/    # 模型
│   │   │   └── repo/    # 仓库
│   │   ├── billing/       # 账务系统
│   │   ├── task/          # 任务队列
│   │   └── config/        # 系统配置
│   │
│   ├── infrastructure/    # 基础设施层
│   │   ├── storage/      # 存储服务
│   │   ├── model/        # 模型API
│   │   └── feature/      # 功能配置
│   │
│   └── plugins/          # 插件层
│       └── masterpiece/  # 智能成片
│           ├── api/
│           ├── service/
│           ├── worker/
│           └── frontend/ # 可选
│
├── tests/
├── requirements.txt
└── main.py
```

## 命名约定

| 类型 | 命名 | 示例 |
|------|------|------|
| API 路由 | `{module}_{action}` | `user_login`, `task_create` |
| Service | `*_service` | `user_service`, `billing_service` |
| Repository | `*_repository` | `user_repository` |
| 模型 | PascalCase | `User`, `Task`, `BillingRecord` |
