# API 路由设计

## 基础框架 API (`/api/core/*`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/core/auth/login | 登录 |
| POST | /api/core/auth/register | 注册 |
| POST | /api/core/auth/refresh | 刷新Token |
| POST | /api/core/auth/logout | 登出 |
| GET | /api/core/users/me | 当前用户信息 |
| PUT | /api/core/users/me | 更新个人信息 |
| GET | /api/core/billing/balance | 查询余额 |
| POST | /api/core/billing/recharge | 充值 |
| GET | /api/core/billing/records | 交易记录 |
| GET | /api/core/tasks | 我的任务列表 |
| GET | /api/core/tasks/{id} | 任务详情 |
| DELETE | /api/core/tasks/{id} | 取消任务 |
| GET | /api/core/system/config | 系统配置 |
| PUT | /api/core/system/config | 更新系统配置 |

## 插件 API (`/api/plugins/{plugin}/*`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/plugins/masterpiece/tasks | 创建任务 |
| POST | /api/plugins/masterpiece/tasks/{id}/confirm | 确认步骤 |
| GET | /api/plugins/masterpiece/config | 插件配置 |
| PUT | /api/plugins/masterpiece/config | 更新配置 |

## 状态码约定

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |
