# 重构研究发现

**项目**: Chef's Eyes (主厨相机)
**日期**: 2026-03-27

---

## 1. 项目概述

### 1.1 基本信息
- **项目名称**: 主厨相机 (Chef's Eyes)
- **项目类型**: 前后端分离的 AI 视觉工作台
- **git 仓库**:
  - 前端: https://github.com/nijihui1987/restaurant-frontend.git
  - 后端: https://github.com/nijihui1987/restaurant-visual-backend.git

### 1.2 技术栈

#### 前端
- Vue 3.5 + TypeScript + Vite 8
- Element Plus 2.13
- Pinia 3.0 (状态管理)
- Vue Router 5.0
- Axios (HTTP)
- @element-plus/icons-vue

#### 后端
- FastAPI + SQLAlchemy + Alembic
- MySQL 数据库
- JWT 认证 (Access Token + Refresh Token)
- 阿里云 OSS + 本地双模式存储

### 1.3 AI 能力集成
| 服务 | 用途 | 模型 |
|------|------|------|
| 火山方舟 Ark | 图片生成 | doubao-seedream-5-0-260128 |
| 火山 veImageX | 图片超分辨率 | 4K/8K |
| 阿里百炼 VL | 图片理解/菜品识别 | qwen-vl-plus |
| 阿里百炼 LLM | 对话/Embedding | qwen-turbo, qwen-plus |
| Minimax LLM | 对话 | MiniMax-Text-01 |
| Qdrant | 向量数据库 | - |

---

## 2. 后端架构分析

### 2.1 当前目录结构
```
backend/app/
├── api/v1/           # 13 个路由文件
│   ├── auth.py
│   ├── users.py
│   ├── health.py
│   ├── config.py
│   ├── llm.py
│   ├── vision.py
│   ├── oss.py
│   ├── library.py
│   ├── vector.py
│   ├── masterpiece.py
│   ├── vip.py
│   ├── billing.py
│   └── gallery.py
├── core/             # 核心模块
│   ├── config.py     # Pydantic Settings
│   ├── database.py   # SQLAlchemy
│   ├── security.py   # JWT/密码
│   ├── exceptions.py # 自定义异常
│   └── logging.py   # 日志
├── models/            # SQLAlchemy 模型 (8个)
├── schemas/          # Pydantic Schema (按业务域分组)
├── services/          # 业务逻辑层 (15+个)
├── repositories/      # 数据访问层 (9个)
├── adapters/         # 外部 API 适配器
│   ├── llm/         # LLM 适配器 (4个)
│   ├── vision/       # 视觉适配器 (4个)
│   └── vector/       # 向量适配器 (1个)
└── utils/
```

### 2.2 API 路由分析

| 路由文件 | 职责 | 调用链 |
|----------|------|--------|
| `auth.py` | 登录/注册/刷新/登出 | → auth_service |
| `users.py` | 用户 CRUD/头像 | → user_service |
| `health.py` | 健康检查 | - |
| `config.py` | 系统配置 CRUD | → config_service |
| `llm.py` | 对话/Embedding | → llm_service → LLM adapters |
| `vision.py` | 生成/理解/增强 | → vision_service → Vision adapters |
| `oss.py` | 文件上传 | → oss_service |
| `library.py` | 管理员图库 | → library_service |
| `vector.py` | Qdrant CRUD | → vector_service → Qdrant adapter |
| `masterpiece.py` | 大师成相核心 | → masterpiece_service (过重) |
| `vip.py` | VIP 管理 | → vip_service |
| `billing.py` | 计费/充值/消费 | → balance_service |
| `gallery.py` | 用户图库 | → gallery_repository |

### 2.3 Service 层问题

#### 过重 Service
1. **`masterpiece_service.py`**
   - 职责: 菜品识别 + 背景匹配 + 图片生成 + 消费扣费
   - 代码量: ~500 行
   - 应该拆分: 4 个独立 Service

2. **`vision_service.py`**
   - 职责: 图片生成 + 图片理解 + 图片增强
   - 应该拆分: 3 个独立 Service

#### 职责重叠
- `oss_service.py` vs `storage_service.py`
  - OSS 操作 vs 统一存储（OSS + 本地）
  - 应该: 合并为 unified_storage_service

### 2.4 外部 API 适配器分析

#### LLM Adapters
| 适配器 | Provider | 功能 |
|--------|----------|------|
| `volcengine_llm.py` | 火山百炼 | chat, embedding |
| `dashscope.py` | 阿里百炼 | chat, embedding |
| `minimax.py` | Minimax | chat |

#### Vision Adapters
| 适配器 | Provider | 功能 |
|--------|----------|------|
| `volc_ark_adapter.py` | 火山方舟 | 图片生成 (Seedream) |
| `volc_imagex_adapter.py` | 火山 veImageX | 超分辨率 |
| `dashscope_vl_adapter.py` | 阿里百炼 VL | 图片理解 |

### 2.5 Repository 层分析

#### 已有的 Repository (9个)
- user_repository
- config_repository
- masterpiece_repository
- gallery_repository
- library_repository
- background_image_repository
- balance_repository
- transaction_repository
- billing_repository

#### 评估
- 覆盖率: 较好，大部分 Model 都有对应 Repository
- 问题: 部分 Service 直接操作 Model，绕过 Repository

---

## 3. 前端架构分析

### 3.1 当前目录结构
```
frontend/src/
├── api/              # 10+ API 文件
│   ├── request.ts    # Axios 实例
│   ├── auth.ts
│   ├── user.ts
│   ├── billing.ts
│   ├── config.ts
│   ├── vip.ts
│   ├── oss.ts
│   ├── vision.ts
│   ├── masterpiece.ts
│   └── gallery.ts
├── stores/           # Pinia stores
│   ├── user.ts
│   ├── config.ts
│   └── feature.ts
├── layouts/          # 布局
│   ├── ResponsiveLayout.vue
│   ├── UserLayout.vue
│   ├── MobileLayout.vue
│   └── MainLayout.vue
├── views/            # 页面 (嵌套深)
│   ├── Login.vue
│   ├── Register.vue
│   ├── user/         # 用户页面
│   ├── mobile/       # 移动端
│   ├── vip/          # VIP
│   └── admin/        # 管理后台
├── components/       # 公共组件
│   ├── LoginTipModal.vue
│   └── billing/
│       └── RechargeModal.vue
├── styles/           # 样式
│   ├── design-system.css
│   └── variables.css
├── App.vue
└── main.ts
```

### 3.2 API 模块分析

| API 文件 | 职责 | 后端对应 |
|----------|------|----------|
| `request.ts` | Axios 实例，拦截器 | - |
| `auth.ts` | 登录/注册/Token | /api/v1/auth |
| `user.ts` | 用户 CRUD | /api/v1/users |
| `billing.ts` | 余额/充值/消费 | /api/v1/billing |
| `config.ts` | 系统配置 | /api/v1/config |
| `vip.ts` | VIP 管理 | /api/v1/vip |
| `oss.ts` | 文件上传 | /api/v1/oss |
| `vision.ts` | AI 视觉 | /api/v1/vision |
| `masterpiece.ts` | 大师成相 | /api/v1/masterpiece |
| `gallery.ts` | 图库 | /api/v1/gallery |

### 3.3 Views 模块分析

#### 用户视图 (src/views/user/)
| 页面 | 职责 |
|------|------|
| `Masterpiece.vue` | 大师成相核心（上传→识别→匹配→生成→消费→下载） |
| `MasterpieceTasks.vue` | 任务列表 |
| `Gallery.vue` | 图库 |
| `Billing.vue` | 余额/充值 |
| `Batch.vue` | 批量处理 |
| `Enhance.vue` | 图片增强 |
| `Wechat.vue` | 微信营销 |
| `Dianping.vue` | 大众点评 |
| `Douyin.vue` | 抖音营销 |
| `Menu.vue` | 菜单生成 |

#### 移动端视图 (src/views/mobile/)
- Home, Tutorial, Profile, Gallery
- masterpiece/Index, Upload, Recognize, Queue

#### 管理后台 (src/views/admin/)
- Dashboard, UserList, VipList
- SystemConfig, FeatureConfig, MasterpieceConfig
- Maintenance, DataQuery, TaskAudit

### 3.4 组件复用分析

#### 复用较好的组件
- `LoginTipModal.vue` - 未登录提示
- `billing/RechargeModal.vue` - 充值弹窗

#### 抽取不完整的
- 没有统一的图片上传组件（散布在各页面）
- 没有统一的图片预览组件
- 没有统一的分页组件封装

---

## 4. 设计系统（保持不变）

### 4.1 颜色变量
```css
--color-primary: #1a1a1a;       /* 主色：深灰/黑 */
--color-accent: warm tan/gold;  /* 强调色：暖棕/金 */
--color-background: #ffffff;    /* 背景：白 */
--color-text: #1a1a1a;         /* 文字：深灰 */
```

### 4.2 字体
```css
font-family: SF Pro, -apple-system, BlinkMacSystemFont, sans-serif;
```

### 4.3 布局特点
- 简洁白底 + 柔和阴影
- 圆角卡片设计
- 充足留白
- Element Plus 定制主题

---

## 5. 重构约束条件

### 5.1 必须保持
- UI 颜色风格 (design-system.css, variables.css)
- 现有功能不变
- API 接口不变（外部契约）
- 认证机制不变

### 5.2 可以改变
- 内部代码组织
- Service 拆分/合并
- Repository 组织
- 前端目录结构
- 文件命名

### 5.3 不涉及
- 数据库结构变更
- 外部 API 集成方式
- 认证机制细节

---

## 6. 关键文件清单

### 6.1 后端关键文件
| 文件 | 重要性 | 说明 |
|------|--------|------|
| `app/main.py` | ⭐⭐⭐ | 路由注册，核心入口 |
| `app/api/v1/*.py` | ⭐⭐⭐ | 所有 API 路由 |
| `app/services/masterpiece_service.py` | ⭐⭐⭐ | 过重，待拆分 |
| `app/services/vision_service.py` | ⭐⭐⭐ | 待拆分 |
| `app/core/config.py` | ⭐⭐ | Settings 配置 |
| `app/core/security.py` | ⭐⭐ | JWT/密码 |

### 6.2 前端关键文件
| 文件 | 重要性 | 说明 |
|------|--------|------|
| `src/api/request.ts` | ⭐⭐⭐ | Axios 实例 |
| `src/api/masterpiece.ts` | ⭐⭐⭐ | 核心功能 API |
| `src/views/user/Masterpiece.vue` | ⭐⭐⭐ | 核心页面 |
| `src/stores/user.ts` | ⭐⭐ | 认证状态 |
| `src/router/*.ts` | ⭐⭐ | 路由配置 |
| `src/styles/design-system.css` | ⭐⭐⭐ | 设计系统（不变）|

---

## 7. 待确认问题

1. **后端 API 分组方案**: 方案 A（目录分组）vs 方案 B（命名约定）
2. **前端 Views 重组**: 是否执行（复杂度较高）
3. **Service 拆分粒度**: 4 个 vs 更细粒度
4. **时间范围**: 重构预计周期
