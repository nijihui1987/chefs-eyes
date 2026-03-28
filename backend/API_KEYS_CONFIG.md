# 后端配置文件和 API Key 说明

> 本文档详细说明后端所有的环境变量配置、第三方 API Key 和接口用途。

---

## 一、环境变量配置 (.env)

### 1.1 数据库配置

| 变量名 | 示例值 | 用途 | 必填 |
|--------|--------|------|------|
| `DATABASE_URL` | `mysql+aiomysql://user:pass@localhost:3306/restaurant_visual` | MySQL 数据库连接字符串 | ✅ |

**说明：**
- 支持 `mysql+aiomysql` (异步) 和 `mysql+pymysql` (同步) 驱动
- 格式：`dialect+driver://user:password@host:port/database`

---

### 1.2 JWT 认证配置

| 变量名 | 示例值 | 默认值 | 用途 |
|--------|--------|--------|------|
| `SECRET_KEY` | `your-random-secret-key` | - | JWT 签名密钥（生产环境必须修改） |
| `ALGORITHM` | `HS256` | HS256 | JWT 加密算法 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | 60 | Access Token 有效期（分钟） |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | 7 | Refresh Token 有效期（天） |
| `REFRESH_TOKEN_COOKIE_NAME` | `refresh_token` | refresh_token | Refresh Token Cookie 名称 |
| `REFRESH_TOKEN_COOKIE_SECURE` | `true` | true | Cookie 是否仅 HTTPS 传输 |
| `REFRESH_TOKEN_COOKIE_SAMESITE` | `lax` | lax | Cookie SameSite 属性 |

---

### 1.3 日志配置

| 变量名 | 示例值 | 默认值 | 用途 |
|--------|--------|--------|------|
| `LOG_LEVEL` | `INFO` | INFO | 日志级别 (DEBUG/INFO/WARNING/ERROR) |
| `LOG_FILE` | `logs/app.log` | logs/app.log | 日志文件路径 |

---

### 1.4 CORS 跨域配置

| 变量名 | 示例值 | 用途 |
|--------|--------|------|
| `CORS_ORIGINS` | `["http://localhost:5174","https://example.com"]` | 允许的跨域来源（JSON 数组或逗号分隔） |

---

## 二、第三方服务 API Key

### 2.1 火山引擎 (Volcengine)

#### 方舟 API - 图片生成

| 变量名 | 示例值 | 用途 |
|--------|--------|------|
| `VOLC_ARK_API_KEY` | `ak-xxxxx` | 火山方舟 API Key |
| `VOLC_ARK_ENDPOINT` | `https://ark.cn-beijing.volces.com/api/v3` | 方舟 API 端点 |
| `VOLC_IMAGE_MODEL` | `doubao-seedream-5-0-260128` | 使用的模型名称 |

**用途：** 大师成相功能生成图片

**API 文档：** https://www.volcengine.com/docs/ ark/

---

#### veImageX - 图像超分

| 变量名 | 示例值 | 用途 |
|--------|--------|------|
| `VOLC_IMAGEX_SERVICE_ID` | `xxxxx` | veImageX 服务 ID |
| `VOLC_IMAGEX_ENDPOINT` | `https://visual.volcengineapi.com` | veImageX API 端点 |

**用途：** 图片高清增强/超分辨率处理

**API 文档：** https://www.volcengine.com/docs/veImageX/

---

### 2.2 阿里云百炼 (DashScope)

#### LLM 大模型

| 变量名 | 示例值 | 用途 |
|--------|--------|------|
| `DASHSCOPE_API_KEY` | `sk-xxxxx` | 阿里百炼 API Key |

**用途：** 大师成相菜品识别（GPT-4o-mini 图片理解）

**API 文档：** https://help.aliyun.com/zh/dashscope/

---

#### Embedding 向量化

| 变量名 | 示例值 | 默认值 | 用途 |
|--------|--------|--------|------|
| `DASHSCOPE_EMBEDDING_API_KEY` | `sk-xxxxx` | - | Embedding API Key |
| `DASHSCOPE_EMBEDDING_ENDPOINT` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | - | API 端点 |
| `DASHSCOPE_EMBEDDING_MODEL` | `text-embedding-v2` | text-embedding-v2 | Embedding 模型 |

**用途：** 文本向量化和相似度检索

---

### 2.3 Qdrant 向量数据库

| 变量名 | 示例值 | 默认值 | 用途 |
|--------|--------|--------|------|
| `QDRANT_HOST` | `localhost` | localhost | Qdrant 服务地址 |
| `QDRANT_PORT` | `6333` | 6333 | Qdrant HTTP 端口 |
| `QDRANT_API_KEY` | `xxxxx` | - | Qdrant API Key（可选） |

**用途：** 背景图向量检索存储和查询

**API 文档：** https://qdrant.tech/documentation/

---

### 2.4 阿里云 OSS 对象存储

| 变量名 | 示例值 | 用途 |
|--------|--------|------|
| `ALIYUN_ACCESS_KEY_ID` | `LTAIxxxxx` | 阿里云 AccessKey ID |
| `ALIYUN_ACCESS_KEY_SECRET` | `xxxxx` | 阿里云 AccessKey Secret |
| `ALIYUN_OSS_BUCKET` | `bucket-name` | OSS Bucket 名称 |
| `ALIYUN_OSS_ENDPOINT` | `oss-cn-hangzhou.aliyuncs.com` | OSS Endpoint |

**用途：** 文件上传和存储（原始图片、生成图片、缩略图等）

**API 文档：** https://help.aliyun.com/zh/oss/

---

## 三、存储配置

| 变量名 | 示例值 | 默认值 | 用途 |
|--------|--------|--------|------|
| `STORAGE_MODE` | `oss` | oss | 存储模式 (oss/local/both) |
| `STORAGE_LOCAL_PATH` | `/var/www/asher2016.cn` | - | 本地存储路径 |
| `STORAGE_BASE_URL` | `https://www.asher2016.cn` | - | 存储基础 URL |

---

## 四、第三方服务汇总

| 服务 | 功能 | 使用的 API/SDK |
|------|------|----------------|
| 火山方舟 | 图片生成 (大师成相) | Ark API |
| 火山 veImageX | 图像超分辨率 | veImageX API |
| 阿里百炼 | 菜品识别 (GPT-4o-mini) | DashScope API |
| 阿里百炼 | 文本向量化 | text-embedding-v2 |
| Qdrant | 向量存储检索 | HTTP API |
| 阿里云 OSS | 文件存储 | oss2 SDK |

---

## 五、OSS 文件夹结构

| 文件夹 | 用途 |
|--------|------|
| `uploads/` | 用户上传原始图片 |
| `generated/` | AI 生成图片 |
| `thumbnails/` | 缩略图 |
| `library/` | 图片库 |
| `masterpiece/` | 大师成相图片 |
| `masterpiece/backgrounds/` | 背景图库 |
| `masterpiece/generated/` | 生成的图片 |
| `masterpiece/watermarks/` | 水印图片 |

---

## 六、配置文件模板

```bash
# .env 文件示例

# 数据库
DATABASE_URL=mysql+aiomysql://user:password@localhost:3306/restaurant_visual

# JWT（生产环境必须修改）
SECRET_KEY=change-this-to-a-random-secret-key-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# 日志
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# CORS
CORS_ORIGINS=["http://localhost:5174","http://127.0.0.1:5174"]

# 火山方舟（图片生成）
VOLC_ARK_API_KEY=your-volc-ark-api-key
VOLC_ARK_ENDPOINT=https://ark.cn-beijing.volces.com/api/v3
VOLC_IMAGE_MODEL=doubao-seedream-5-0-260128

# 火山 veImageX（图像超分）
VOLC_IMAGEX_SERVICE_ID=your-service-id
VOLC_IMAGEX_ENDPOINT=https://visual.volcengineapi.com

# 阿里百炼（LLM + Embedding）
DASHSCOPE_API_KEY=your-dashscope-api-key
DASHSCOPE_EMBEDDING_API_KEY=your-embedding-api-key
DASHSCOPE_EMBEDDING_ENDPOINT=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_EMBEDDING_MODEL=text-embedding-v2

# Qdrant 向量数据库
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_API_KEY=

# 阿里云 OSS
ALIYUN_ACCESS_KEY_ID=your-access-key-id
ALIYUN_ACCESS_KEY_SECRET=your-access-key-secret
ALIYUN_OSS_BUCKET=your-bucket-name
ALIYUN_OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com

# 存储配置
STORAGE_MODE=oss
STORAGE_LOCAL_PATH=/var/www/asher2016.cn
STORAGE_BASE_URL=https://www.asher2016.cn
```

---

## 七、数据库配置表 (configs 表)

除环境变量外，部分配置存储在数据库 `configs` 表中：

### 7.1 系统配置 (group_key: system)

| config_key | 说明 | 管理方式 |
|------------|------|----------|
| `announcement` | 顶通公告 | Admin API |
| `tutorial` | 使用教程 | Admin API |
| `logo` | Logo 配置 | Admin API |
| `contact_author` | 联系作者 | Admin API |
| `coin_exchange_rate` | 代币兑换比例 | Admin API |
| `bulk_discount_threshold` | 批量充值优惠阈值 | Admin API |
| `bulk_discount_rate` | 批量充值优惠比例 | Admin API |
| `allow_vip_recharge` | 是否允许 VIP 充值 | Admin API |
| `allow_user_recharge` | 是否允许普通用户充值 | Admin API |

### 7.2 速率限制配置 (group_key: rate_limit)

| config_key | 类型 | 默认值 | 说明 |
|------------|------|--------|------|
| `window_seconds` | int | 300 | 时间窗口（秒） |
| `max_attempts` | int | 3 | 最大尝试次数 |
| `block_seconds` | int | 900 | 阻止时间（秒） |

### 7.3 大师成相配置 (group_key: masterpiece)

| config_key | 说明 |
|------------|------|
| `system_prompt` | 系统提示词 |
| `user_template` | 用户提示词模板 |
| `suffix` | 固定后缀 |
| `editable_fields` | 可编辑字段 |
| `visible_fields` | 可见字段 |
| `coin_cost_preview` | 预览消耗积分 |
| `background_count_x` | 背景图数量 |
| `select_count_max` | 最多选背景图数量 |
| `watermark_text` | 水印文字 |
| `watermark_position` | 水印位置 |
| `watermark_opacity` | 水印透明度 |
| `coin_cost_per_image` | 每张图片积分 |
| `max_select_output` | 最多输出图片数量 |
| `hd_enhance_coin` | 高清增强积分 |

---

## 八、API 端点汇总

### 8.1 认证相关
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/refresh` - 刷新 Token
- `POST /api/v1/auth/logout` - 登出

### 8.2 用户管理
- `GET /api/v1/users` - 用户列表 (Admin)
- `GET /api/v1/users/me` - 当前用户信息
- `PUT /api/v1/users/me` - 更新当前用户

### 8.3 大师成相
- `POST /api/v1/masterpiece/recognize` - 菜品识别
- `POST /api/v1/masterpiece/tasks` - 创建任务
- `GET /api/v1/masterpiece/tasks` - 任务列表
- `POST /api/v1/masterpiece/tasks/{id}/generate` - 触发生成
- `POST /api/v1/masterpiece/tasks/{id}/consume` - 确认消费
- `DELETE /api/v1/masterpiece/tasks/{id}` - 删除任务
- `POST /api/v1/masterpiece/tasks/{id}/restore` - 恢复任务 (Admin)

### 8.4 图库
- `GET /api/v1/gallery/images` - 获取图库列表
- `DELETE /api/v1/gallery/images/{id}` - 删除图片

### 8.5 配置管理
- `GET /api/v1/config/system/announcement` - 获取公告
- `PUT /api/v1/config/system/announcement` - 保存公告 (Admin)
- `GET /api/v1/config/system/contact-author` - 获取联系方式
- `PUT /api/v1/config/system/contact-author` - 保存联系方式 (Admin)

### 8.6 VIP 管理
- `GET /api/v1/vips` - VIP 列表 (Admin)
- `GET /api/v1/vips/{id}/users` - VIP 下属用户 (Admin)

### 8.7 账务系统
- `GET /api/v1/billing/balance` - 查询余额
- `POST /api/v1/billing/recharge` - 充值
- `POST /api/v1/billing/transfer` - 划拨 (Admin/VIP)
- `POST /api/v1/billing/consume` - 消费扣费
- `GET /api/v1/billing/records` - 交易记录

---

## 九、环境变量获取方式

### 9.1 火山引擎
1. 登录 https://console.volcengine.com/
2. 访问 API Key 管理页面
3. 创建 API Key 并妥善保存

### 9.2 阿里云百炼
1. 登录 https://dashscope.console.aliyun.com/
2. 访问 API-Key 管理页面
3. 创建 API Key

### 9.3 Qdrant
- 本地部署：默认无需认证
- 云服务：在控制台获取 API Key

### 9.4 阿里云 OSS
1. 登录 https://oss.console.aliyun.com/
2. 访问 AccessKey 管理
3. 创建 AccessKey（建议使用 RAM 用户）
