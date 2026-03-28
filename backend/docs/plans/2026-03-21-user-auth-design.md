# 用户认证模块详细设计

**日期**: 2026-03-21
**状态**: 已确认，等待实现

---

## 1. 需求概述

客户基础流程：
1. 客户通过前端注册（账号密码 或 手机号验证码）
2. 注册后登录到工作台
3. 用户可配置个人资料和权限
4. 调用功能时保证安全

---

## 2. 数据模型变更

### 2.1 用户表新增字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| phone | VARCHAR(20) | 否 | 手机号，注册时自动填入 |
| avatar | VARCHAR(500) | 否 | 头像URL，默认系统头像 |
| company_name | VARCHAR(100) | 否 | 公司/店铺名称 |
| notes | TEXT | 否 | 备注说明 |

### 2.2 数据归属预留字段

| 字段 | 类型 | 说明 |
|------|------|------|
| parent_user_id | INT | 上级用户ID，VIP创建的用户指向该VIP |

### 2.3 禁用状态

使用现有 `is_active` 字段：
- `is_active=True`: 正常用户
- `is_active=False`: 禁用用户

---

## 3. 注册登录流程

### 3.1 账号密码注册

```
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "xxx",       // 必填，3-50字符
  "password": "xxx",       // 必填，最少6字符
  "phone": "13800138000"   // 可选
}
```

响应：
```json
{
  "access_token": "xxx",
  "token_type": "bearer"
}
```

### 3.2 手机号验证码注册（预留）

```
POST /api/v1/auth/register/phone
Content-Type: application/json

{
  "phone": "13800138000",
  "code": "123456"  // 预留，暂不验证
}
```

**注意**: 手机号接口预留开发，本地不做功能性验证，后续接入验证码平台。

### 3.3 账号密码登录

```
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "xxx",
  "password": "xxx"
}
```

### 3.4 手机号验证码登录（预留）

```
POST /api/v1/auth/login/phone
Content-Type: application/json

{
  "phone": "13800138000",
  "code": "123456"  // 预留
}
```

---

## 4. Token 机制

### 4.1 Token 类型

| 类型 | 有效期 | 存储 | 说明 |
|------|--------|------|------|
| Access Token | 1小时 | 返回前端 | 用于API认证 |
| Refresh Token | 7天 | HTTP Only Cookie | 无感续期 |

### 4.2 刷新流程

```
请求 → 检查 Access Token 有效
  → 有效 → 正常处理
  → 过期 → 用 Refresh Token 换取新 Token
  → Refresh Token 也过期 → 重新登录
```

### 4.3 多设备支持

- 允许多设备同时登录
- 每个设备独立 Token
- Refresh Token 按设备管理

### 4.4 登出

```
POST /api/v1/auth/logout
Authorization: Bearer <access_token>
```

- 清除 Refresh Token Cookie
- Access Token 失效（加入黑名单）

---

## 5. 权限控制

### 5.1 角色定义

| 角色 | 权限范围 |
|------|----------|
| ADMIN | 全部用户和数据；系统配置管理 |
| VIP | 自己的数据 + 下级USER的数据；套餐内功能 |
| USER | 自己的数据；基础功能 |

### 5.2 权限继承关系

ADMIN > VIP > USER

### 5.3 权限判断

```python
def can_access_user_data(current_user, target_user):
    """判断当前用户是否能访问目标用户的数据"""
    if current_user.role == ADMIN:
        return True
    if current_user.id == target_user.id:
        return True
    if current_user.role == VIP and target_user.parent_user_id == current_user.id:
        return True
    return False
```

---

## 6. 禁用用户处理

| 场景 | 行为 |
|------|------|
| 登录 | 允许登录，返回 `is_disabled=true` |
| API调用 | 返回 403：`"账号已被禁用"` |
| 数据 | 保留不删除 |

### 6.1 实现方式

在 `require_active_user` 依赖中检查：
```python
async def require_active_user(request: Request):
    # 先验证 Token
    # 再检查 is_active 状态
    if not user.is_active:
        raise AuthorizationError("账号已被禁用")
```

---

## 7. API 端点汇总

### 7.1 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/v1/auth/register | 账号密码注册 | 否 |
| POST | /api/v1/auth/register/phone | 手机号注册（预留） | 否 |
| POST | /api/v1/auth/login | 账号密码登录 | 否 |
| POST | /api/v1/auth/login/phone | 手机号登录（预留） | 否 |
| POST | /api/v1/auth/refresh | 刷新Token | Refresh Cookie |
| POST | /api/v1/auth/logout | 登出 | Access Token |

### 7.2 用户管理接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /api/v1/users/me | 获取当前用户资料 | 登录用户 |
| PUT | /api/v1/users/me | 修改当前用户资料 | 登录用户 |
| POST | /api/v1/users/me/avatar | 上传头像 | 登录用户 |
| PUT | /api/v1/users/password | 修改密码 | 登录用户 |
| GET | /api/v1/users/ | 用户列表 | ADMIN |
| POST | /api/v1/users/ | 创建用户 | ADMIN/VIP |
| GET | /api/v1/users/{id} | 用户详情 | ADMIN/VIP(下级) |
| PUT | /api/v1/users/{id} | 更新用户 | ADMIN/VIP(下级) |
| DELETE | /api/v1/users/{id} | 删除用户 | ADMIN |
| PUT | /api/v1/users/{id}/disable | 禁用/启用用户 | ADMIN |

---

## 8. 文件变更清单

### 8.1 数据库迁移

- `alembic/versions/003_add_user_fields.py` - 新增 phone, avatar, company_name, notes, parent_user_id 字段

### 8.2 Model 变更

- `app/models/user.py` - 添加新字段

### 8.3 Schema 变更

- `app/schemas/user.py` - 添加新字段到 UserCreate, UserUpdate, UserResponse
- `app/schemas/auth.py` - 添加手机号相关 Schema

### 8.4 Service 变更

- `app/services/auth_service.py` - 添加手机号登录、Refresh Token 逻辑

### 8.5 Security 变更

- `app/core/security.py` - 添加 Refresh Token 创建/验证、禁用用户检查

### 8.6 API 变更

- `app/api/v1/auth.py` - 添加 /register/phone, /login/phone, /refresh, /logout
- `app/api/v1/users.py` - 添加 /me/avatar, /{id}/disable

### 8.7 Repository 变更

- `app/repositories/user_repository.py` - 添加按手机号查询

---

## 9. 默认头像

默认头像使用系统内置默认图片：
- 路径：`/static/images/default_avatar.png`
- 或使用 Gravatar 兼容的默认图

---

## 10. 待预留功能

以下功能标记为预留，暂不实现：

1. **手机号验证码注册/登录** - 接口预留，验证码暂不验证
2. **Refresh Token 黑名单** - 登出后 Access Token 仍可用直到过期（可接受的安全权衡）
3. **数据归属查询（parent_user_id）** - VIP 管理下级 USER 的数据隔离

---

## 11. 实现优先级

1. **P0 - 核心**：用户表字段扩展、注册登录修改
2. **P0 - 核心**：Token 机制（Access + Refresh）
3. **P1 - 重要**：禁用用户检查
4. **P2 - 预留**：手机号验证码接口
