# 执行计划

## Phase 1: 核心层（可并行执行）

| 子任务 | 内容 | 目录 | 依赖 |
|--------|------|------|------|
| 1.1 | 数据库连接 + ORM | `backend/app/core/database/` | 无 |
| 1.2 | 插件管理器 | `backend/app/core/plugin/` | 1.1 |
| 1.3 | 事件总线 | `backend/app/core/event/` | 1.1 |

## Phase 2: 基础框架层

| 子任务 | 内容 | 目录 | 依赖 |
|--------|------|------|------|
| 2.1 | 用户系统（认证/JWT/权限）| `backend/app/foundation/user/` | Phase 1 |
| 2.2 | 账务系统（余额/充值/消费）| `backend/app/foundation/billing/` | Phase 1 |
| 2.3 | 任务队列（状态机引擎）| `backend/app/foundation/task/` | Phase 1 |
| 2.4 | 系统配置管理 | `backend/app/foundation/config/` | Phase 1 |

## Phase 3: 基础设施层

| 子任务 | 内容 | 目录 | 依赖 |
|--------|------|------|------|
| 3.1 | 存储服务（OSS）| `backend/app/infrastructure/storage/` | Phase 2 |
| 3.2 | 模型 API 管理 | `backend/app/infrastructure/model/` | Phase 2 |
| 3.3 | 功能配置管理 | `backend/app/infrastructure/feature/` | Phase 2 |

## Phase 4: 第一个插件

| 子任务 | 内容 | 目录 | 依赖 |
|--------|------|------|------|
| 4.1 | 插件注册与发现 | `backend/app/plugins/masterpiece/` | Phase 3 |
| 4.2 | API 路由实现 | `backend/app/plugins/masterpiece/api/` | Phase 3 |
| 4.3 | 状态机流程 | `backend/app/plugins/masterpiece/service/` | Phase 3 |
| 4.4 | 用户确认机制 | - | Phase 4.3 |
| 4.5 | 前端页面 | `frontend/` | Phase 4.2 |

---

## 当前执行状态

| 子任务 | 状态 | 执行智能体 |
|--------|------|-----------|
| 1.1 数据库连接 | complete | - |
| 1.2 插件管理器 | complete | - |
| 1.3 事件总线 | complete | - |
| 2.1 用户系统 | complete | - |
| 2.2 账务系统 | complete | - |
| 2.3 任务队列 | complete | - |
| 2.4 系统配置 | complete | - |
| 3.1 存储服务 | complete | - |
| 3.2 模型API | complete | - |
| 3.3 功能配置 | complete | - |
| 4.1 插件注册 | complete | - |
| 4.2 API路由 | complete | - |
| 4.3 状态机流程 | complete | - |
| 4.4 确认机制 | complete | - |
| 4.5 前端页面 | complete | - |

---

## Phase 5: 集成测试与修复 (2026-03-28)

| 子任务 | 内容 | 状态 |
|--------|------|------|
| 5.1 | 路由前缀修复 | ✅ complete |
| 5.2 | 数据库迁移修复 | ✅ complete |
| 5.3 | SessionLocal 导出修复 | ✅ complete |
| 5.4 | billing task_id 问题修复 | ✅ complete |
| 5.5 | 前端 TypeScript 修复 | ✅ complete |
| 5.6 | f-string 语法修复 | ✅ complete |

**测试结果**：
- ✅ 认证 API (/api/core/auth/*)
- ✅ 任务 API (/api/core/tasks/*)
- ✅ 配置 API (/api/core/system/config/*)
- ✅ 账务 API (/api/core/billing/*)
- ✅ 智能成片插件 (/api/plugins/masterpiece/*)
- ✅ 前端构建 (npm run build)
