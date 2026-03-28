# 进度追踪

**项目**: 餐饮视觉工作台后端
**更新日期**: 2026-03-21

---

## 当前状态

**状态**: OSS 模块已完成 ⭐ NEW

---

## 已完成

### 基础架构搭建
- [x] 项目目录结构
- [x] 核心配置（数据库、认证、日志）
- [x] 用户模块 API（登录、注册）
- [x] Alembic 迁移配置
- [x] API 文档

### 用户认证模块 ⭐ NEW
- [x] 用户表字段扩展（phone, avatar, company_name, notes, parent_user_id）
- [x] 双Token机制（Access Token + Refresh Token）
- [x] 手机号登录/注册接口（预留）
- [x] 权限体系（ADMIN/VIP/USER 三级）
- [x] 禁用用户功能
- [x] 个人资料修改
- [x] 头像上传
- [x] 数据库迁移脚本（003, 004）

### 模块 4: 视觉模型模块
- [x] 适配器架构（VisionAdapter 基类 + 工厂模式）
- [x] 火山方舟图片生成适配器（volc_ark_adapter）
- [x] 火山 veImageX 超分适配器（volc_imagex_adapter）
- [x] 阿里百炼视觉理解适配器（dashscope_vl_adapter）
- [x] 视觉服务层（vision_service）
- [x] 视觉 API 路由（image/generate, image/understand, image/enhance）
- [x] 缩略图服务（thumbnail_service）
- [x] Schema 定义（ImageGenerateRequest/Response, ImageUnderstandRequest/Response, ImageEnhanceRequest/Response）

### OSS 模块 ⭐ NEW
- [x] OSS 服务层（oss_service.py）
- [x] OSS Schema（oss.py）
- [x] OSS API 路由（POST /api/v1/oss/upload）
- [x] main.py 注册路由

---

## 规划
- [x] 需求确认
- [x] 技术选型
- [x] 架构设计
- [x] 开发计划编写

---

## 进行中

### 模块 2: 配置模块
- [x] 数据库设计 (SystemConfig 模型 + 迁移 002)
- [x] API 实现 (完整 CRUD + 加密支持)

### 模块 3: LLM 模块
- [ ] 适配器架构
- [ ] 火山引擎百炼
- [ ] 阿里百炼
- [ ] Minimax
- [ ] 火山方舟

### 模块 4: 视觉模型模块
- [x] OSS 服务
- [x] 火山视觉（方舟图片生成）
- [x] 火山方舟（veImageX 超分）
- [x] 阿里百炼（视觉理解）

### 模块 5: 向量模块
- [ ] Qdrant 适配器
- [ ] 向量 CRUD API

---

## 日志

### 2026-03-21
- ✅ 完成用户认证模块详细设计
- ✅ 实现用户表字段扩展（phone, avatar, company_name, notes, parent_user_id）
- ✅ 实现双Token机制（Access Token 1小时 + Refresh Token 7天）
- ✅ 实现手机号登录/注册接口（预留，验证码暂不验证）
- ✅ 实现权限体系（ADMIN/VIP/USER 三级权限控制）
- ✅ 实现禁用用户功能
- ✅ 实现个人资料修改和头像上传
- ✅ 执行数据库迁移（003, 004）
- ✅ 测试验证所有功能
- 完成需求确认（用户、配置、LLM、视觉模型、向量模块）
- 确定 LLM Provider: 火山引擎百炼、火山引擎方舟、阿里百炼、Minimax
- 确定向量数据库: Qdrant
- 创建详细开发计划
- ✅ 实现视觉模型模块（适配器架构、火山方舟、火山veImageX、阿里百炼）
- ✅ 实现视觉服务层和 API 路由
- ✅ 添加缩略图服务支持
- ✅ 完成 OSS 模块（API 路由 + Schema）

---

## 下一步行动

1. 开始 Phase 2: 配置模块开发
2. 阅读各 LLM Provider API 文档
3. 准备 Qdrant 环境

---

## 变更文件清单

| 文件 | 说明 |
|------|------|
| alembic/versions/003_add_user_fields.py | 用户表字段扩展迁移 |
| alembic/versions/004_fix_email_nullable.py | email字段可空修正 |
| app/models/user.py | 新增字段和方法 |
| app/core/config.py | Refresh Token配置 |
| app/core/security.py | Token生成验证、Cookie管理 |
| app/schemas/auth.py | 认证Schema变更 |
| app/schemas/user.py | 用户Schema变更 |
| app/repositories/user_repository.py | 新增方法 |
| app/services/auth_service.py | 认证服务变更 |
| app/services/user_service.py | 用户服务增强 |
| app/api/v1/auth.py | 新增端点 |
| app/api/v1/users.py | 新增端点 |
| app/main.py | 静态文件服务 |
| static/images/default_avatar.svg | 默认头像 |

### 视觉模型模块文件

| 文件 | 说明 |
|------|------|
| app/adapters/vision/base.py | VisionAdapter 基类 |
| app/adapters/vision/volc_ark_adapter.py | 方舟图片生成适配器 |
| app/adapters/vision/volc_imagex_adapter.py | veImageX 超分适配器 |
| app/adapters/vision/dashscope_vl_adapter.py | 百炼视觉理解适配器 |
| app/adapters/vision/factory.py | 适配器工厂 |
| app/schemas/vision.py | 视觉 Schema 定义 |
| app/services/vision_service.py | 视觉服务层 |
| app/services/thumbnail_service.py | 缩略图服务 |
| app/services/oss_service.py | OSS 服务增强 |
| app/api/v1/vision.py | 视觉 API 路由 |
| app/core/config.py | 视觉模型配置项 |
| requirements.txt | 添加 httpx, Pillow 依赖 |

### OSS 模块文件

| 文件 | 说明 |
|------|------|
| app/schemas/oss.py | OSS Schema 定义 |
| app/api/v1/oss.py | OSS 上传 API |
| app/main.py | 注册 OSS 路由 |
