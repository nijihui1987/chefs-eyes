# 配置模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 配置分组

| 分组 | 说明 |
|------|------|
| `llm` | 大语言模型配置 |
| `vision` | 视觉生成模型配置 |
| `oss` | 对象存储配置 |
| `vector` | 向量数据库配置 |
| `system` | 系统配置 |

---

## 2. LLM 配置项

### 2.1 火山引擎（豆包）

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `volc_llm_api_key` | 加密 | 是 | API Key |
| `volc_llm_endpoint` | 普通 | 是 | `https://ark.cn-beijing.volces.com/api/v3` |
| `volc_llm_model` | 普通 | 是 | 默认模型：`doubao-pro-32k` |

### 2.2 阿里百炼（千问）

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `dashscope_api_key` | 加密 | 是 | API Key |
| `dashscope_endpoint` | 普通 | 是 | `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation` |
| `dashscope_model` | 普通 | 是 | 默认模型：`qwen-plus` |

### 2.3 Minimax

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `minimax_api_key` | 加密 | 是 | API Key |
| `minimax_endpoint` | 普通 | 是 | `https://api.minimaxi.com/anthropic` |
| `minimax_model` | 普通 | 是 | 默认模型：`MiniMax-M2.7-highspeed` |

---

## 3. Vision 配置项

### 3.1 火山引擎方舟（图片生成）

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `volc_ark_api_key` | 加密 | 是 | API Key（与 LLM 共用） |
| `volc_ark_endpoint` | 普通 | 是 | `https://ark.cn-beijing.volces.com/api/v3/images/generations` |
| `volc_image_model` | 普通 | 是 | 默认图片模型：`doubao-seedream-5-0-lite` |

### 3.2 火山引擎 veImageX（图像超分）

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `volc_imagex_service_id` | 普通 | 是 | veImageX 服务 ID |
| `volc_imagex_endpoint` | 普通 | 是 | veImageX API 端点 |

**图像超分说明**：
- 使用 veImageX 的 AI 图像超分辨率能力
- 模型：`ai_sr_model_v2`
- 支持 2-8 倍超分
- 文档：https://www.volcengine.com/docs/85621/2164806

### 3.3 阿里百炼（图片理解）

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `dashscope_vl_model` | 普通 | 是 | 默认图片理解模型：`qwen-vl-plus` |

### 3.4 视频生成（暂不配置）

视频生成配置预留，待后续接入。

---

## 4. Vector 配置项

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `qdrant_path` | 普通 | 是 | Qdrant 数据存储路径 |
| `qdrant_port` | 普通 | 是 | Qdrant 端口，默认 6333 |
| `dashscope_embedding_api_key` | 加密 | 是 | 阿里百炼 API Key（用于 Embedding） |
| `dashscope_embedding_endpoint` | 普通 | 是 | Embedding 端点 |
| `dashscope_embedding_model` | 普通 | 是 | `text-embedding-v2` |

---

## 5. OSS 配置项

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `aliyun_access_key` | 加密 | 是 | Access Key |
| `aliyun_secret_key` | 加密 | 是 | Secret Key |
| `aliyun_bucket` | 普通 | 是 | Bucket 名称 |
| `aliyun_endpoint` | 普通 | 是 | `oss-cn-hangzhou.aliyuncs.com` |
| `aliyun_region` | 普通 | 是 | 区域：`oss-cn-hangzhou` |

---

## 6. System 配置项

| 配置键 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `default_avatar` | 普通 | 是 | 默认头像 URL |

---

## 7. 配置可见性

| 分组 | 可见性 | 权限 |
|------|--------|------|
| llm | 仅 ADMIN | 可查看、可修改 |
| vision | 仅 ADMIN | 可查看、可修改 |
| oss | 仅 ADMIN | 可查看、可修改 |
| vector | 仅 ADMIN | 可查看、可修改 |
| system | 仅 ADMIN | 可查看、可修改 |

**说明**：所有配置均为系统级配置，仅管理员可操作。

---

## 8. 配置加密

以下配置项需要加密存储：
- `volc_llm_api_key`
- `dashscope_api_key`
- `minimax_api_key`
- `volc_ark_api_key`
- `dashscope_embedding_api_key`
- `aliyun_access_key`
- `aliyun_secret_key`

---

## 9. API 端点

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /api/v1/config/ | 获取所有配置列表 | ADMIN |
| GET | /api/v1/config/groups | 获取所有配置分组 | ADMIN |
| GET | /api/v1/config/{group_key} | 获取指定分组的配置 | ADMIN |
| GET | /api/v1/config/{group_key}/{config_key} | 获取单个配置项 | ADMIN |
| POST | /api/v1/config/ | 创建配置 | ADMIN |
| PUT | /api/v1/config/{config_id} | 更新配置（按 ID） | ADMIN |
| DELETE | /api/v1/config/{config_id} | 删除配置 | ADMIN |

---

## 10. 配置数据结构

```json
{
  "llm": {
    "volc_llm_api_key": "****",
    "volc_llm_endpoint": "https://ark.cn-beijing.volces.com/api/v3",
    "volc_llm_model": "doubao-pro-32k",
    "dashscope_api_key": "****",
    "dashscope_endpoint": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "dashscope_model": "qwen-plus",
    "minimax_api_key": "****",
    "minimax_endpoint": "https://api.minimaxi.com/anthropic",
    "minimax_model": "MiniMax-M2.7-highspeed"
  },
  "vision": {
    "volc_ark_api_key": "****",
    "volc_ark_endpoint": "https://ark.cn-beijing.volces.com/api/v3/images/generations",
    "volc_image_model": "doubao-seedream-5-0-lite",
    "volc_imagex_service_id": "",
    "volc_imagex_endpoint": "",
    "dashscope_vl_model": "qwen-vl-plus"
  },
  "oss": {
    "aliyun_access_key": "****",
    "aliyun_secret_key": "****",
    "aliyun_bucket": "",
    "aliyun_endpoint": "https://oss-cn-hangzhou.aliyuncs.com",
    "aliyun_region": "oss-cn-hangzhou"
  },
  "vector": {
    "qdrant_path": "./data/qdrant",
    "qdrant_port": 6333,
    "dashscope_embedding_api_key": "****",
    "dashscope_embedding_endpoint": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-embedding/embedding",
    "dashscope_embedding_model": "text-embedding-v2"
  },
  "system": {
    "default_avatar": "https://example.com/default_avatar.png"
  }
}
```

---

## 11. 待后续开发

1. **视频生成配置** - 待接入视频生成模型时配置
2. **套餐定价模块** - 预留，暂不开发
