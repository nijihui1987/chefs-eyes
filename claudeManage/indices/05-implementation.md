# 实现计划

## Phase 1: 核心层

| 步骤 | 内容 | 文件 |
|------|------|------|
| 1.1 | 数据库连接 + ORM 设置 | `core/database/` |
| 1.2 | 插件管理器（扫描/注册/生命周期）| `core/plugin/` |
| 1.3 | 事件总线 | `core/event/` |

## Phase 2: 基础框架层

| 步骤 | 内容 | 文件 |
|------|------|------|
| 2.1 | 用户系统（认证/JWT/权限）| `foundation/user/` |
| 2.2 | 账务系统（余额/充值/消费）| `foundation/billing/` |
| 2.3 | 任务队列（状态机引擎）| `foundation/task/` |
| 2.4 | 系统配置管理 | `foundation/config/` |

## Phase 3: 基础设施层

| 步骤 | 内容 | 文件 |
|------|------|------|
| 3.1 | 存储服务（OSS）| `infrastructure/storage/` |
| 3.2 | 模型 API 管理 | `infrastructure/model/` |
| 3.3 | 功能配置管理 | `infrastructure/feature/` |

## Phase 4: 第一个插件

| 步骤 | 内容 | 文件 |
|------|------|------|
| 4.1 | 插件注册与发现 | `plugins/masterpiece/` |
| 4.2 | API 路由实现 | `plugins/masterpiece/api/` |
| 4.3 | 状态机流程 | `plugins/masterpiece/service/` |
| 4.4 | 用户确认机制 | - |
| 4.5 | 前端页面 | `plugins/masterpiece/frontend/` |

## 验证清单

- [ ] 后端启动正常
- [ ] 登录/注册功能正常
- [ ] 创建任务成功
- [ ] 状态推进正确
- [ ] 用户确认后继续生成
- [ ] 任务完成后结果正确
