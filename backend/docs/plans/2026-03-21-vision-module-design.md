# 视觉模型模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 功能范围

| 功能 | 供应商 | 模型 | 状态 |
|------|--------|------|------|
| 图片生成 | 火山引擎方舟 | `doubao-seedream-5-0-lite` 等 | ✅ |
| 图片理解/问答 | 阿里百炼 | `qwen-vl-plus` | ✅ |
| 图像超分 | 火山引擎 veImageX | `jimeng_i2i_seed3_tilesr_cvtob` | ✅ |
| 视频生成 | - | - | ❌ 暂不配置 |

---

## 2. API 端点

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /api/v1/vision/image/generate | 图片生成 | 登录用户 |
| POST | /api/v1/vision/image/understand | 图片理解/问答 | 登录用户 |
| POST | /api/v1/vision/image/enhance | 图像超分 | 登录用户 |
| GET | /api/v1/vision/image/enhance/{task_id} | 查询超分任务状态 | 登录用户 |

---

## 3. 图片生成接口

### 3.1 Endpoint

```
POST https://ark.cn-beijing.volces.com/api/v3/images/generations
```

### 3.2 请求格式

```json
POST /api/v1/vision/image/generate
{
  "model": "doubao-seedream-5-0-lite",  // 可选，默认值从配置获取
  "prompt": "充满活力的特写编辑肖像，模特眼神犀利...",
  "size": "2048x2048",                   // 可选，默认 2048x2048
  "image": "https://xxx/参考图.png",      // 可选，图生图时传入
  "watermark": false,                     // 可选，默认 true
  "response_format": "url"                // 可选，默认 url
}
```

### 3.3 支持的参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| model | string | 是 | - | 模型 ID |
| prompt | string | 是 | - | 图片描述 |
| size | string | 否 | `2048x2048` | 图片尺寸 |
| image | string/array | 否 | - | 参考图 URL 或 Base64 |
| watermark | boolean | 否 | `true` | 是否添加水印 |
| response_format | string | 否 | `url` | 返回格式：url 或 b64_json |
| guidance_scale | float | 否 | 5.5 | 提示词权重 (1-10) |

### 3.4 Size 参数（seedream-5.0-lite）

**方式1 - 分辨率**：`2K`, `3K`

**方式2 - 宽高像素值**：

| 宽高比 | 2K 分辨率 | 3K 分辨率 |
|--------|-----------|-----------|
| 1:1 | 2048x2048 | 3072x3072 |
| 4:3 | 2304x1728 | 3456x2592 |
| 3:4 | 1728x2304 | 2592x3456 |
| 16:9 | 2848x1600 | 4096x2304 |
| 9:16 | 1600x2848 | 2304x4096 |
| 21:9 | 3136x1344 | 4704x2016 |

### 3.5 支持的模型

| 模型 | 支持的尺寸 | 说明 |
|------|-----------|------|
| `doubao-seedream-5-0-lite` | 2K/3K | 最新版，支持组图 |
| `doubao-seedream-4.5` | 2K/4K | 支持组图 |
| `doubao-seedream-4.0` | 1K/2K/4K | 稳定版 |
| `doubao-seedream-3.0-t2i` | - | 仅文生图 |
| `doubao-seededit-3.0-i2i` | adaptive | 仅图生图 |

**模型选择**：通过配置管理，运行时可选切换

---

## 4. 图片理解接口

### 4.1 Endpoint

```
POST https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
```

### 4.2 请求格式

```json
POST /api/v1/vision/image/understand
{
  "model": "qwen-vl-plus",  // 可选，默认 qwen-vl-plus
  "image_url": "https://xxx.jpg",
  "question": "这张图片里有什么？"
}
```

### 4.3 支持的参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| model | string | 否 | `qwen-vl-plus` | 模型 ID |
| image_url | string | 是 | - | 图片 URL |
| question | string | 是 | - | 问题/指令 |

### 4.4 响应格式

```json
{
  "answer": "这张图片展示了一个餐厅场景，有一张木桌...",
  "usage": {
    "prompt_tokens": 100,
    "completion_tokens": 50,
    "total_tokens": 150
  }
}
```

### 4.5 支持的模型

| 模型 | 特点 |
|------|------|
| `qwen-vl-plus` | 稳定版视觉理解 |
| `qwen3.5-plus` | 最新版，支持深度思考 |

**模型选择**：通过配置管理，运行时可选切换

---

## 5. 图像超分接口

### 3.4 响应格式

```json
{
  "task_id": "xxx",
  "status": "completed",
  "images": [
    {
      "url": "https://oss.example.com/images/xxx.jpg",
      "thumbnail_url": "https://oss.example.com/thumbnails/xxx.jpg",
      "width": 1920,
      "height": 1440
    }
  ]
}
```

### 3.5 处理流程

```
1. 验证请求参数
2. 如果有 image 参数（参考图）：
   - 下载参考图
   - 上传到 OSS
3. 调用方舟图片生成 API
4. 轮询任务状态直到完成
5. 下载生成结果
6. 生成缩略图（720P）
7. 上传原图 + 缩略图到 OSS
8. 返回图片 URL 列表
```

---

## 4. 图像超分接口

### 4.1 请求格式

```json
POST /api/v1/vision/image/enhance
{
  "image_url": "https://xxx/原图.jpg",
  "resolution": "4k"      // 可选，默认 "4k"，可选值: "4k", "8k"
}
```

### 4.2 支持的参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| image_url | string | 是 | - | 待处理图片 URL |
| resolution | string | 否 | `4k` | 输出分辨率，可选 `4k` 或 `8k` |

### 4.3 输入限制

| 限制项 | 要求 |
|--------|------|
| 图片格式 | JPEG、PNG（建议 JPEG） |
| 文件大小 | 最大 4.7MB |
| 分辨率 | 最大 4096 × 4096 |

### 4.4 响应格式

```json
{
  "task_id": "7392616336519610409",
  "status": "pending"
}
```

### 4.5 查询任务

```
GET /api/v1/vision/image/enhance/{task_id}
```

响应：
```json
{
  "task_id": "7392616336519610409",
  "status": "done",        // pending, generating, done, failed
  "image": {
    "url": "https://oss.example.com/images/xxx.jpg",
    "thumbnail_url": "https://oss.example.com/thumbnails/xxx.jpg",
    "width": 3840,
    "height": 2160
  }
}
```

### 4.6 处理流程

```
1. 验证图片格式和大小
2. 调用提交任务 API → 获取 task_id
3. 返回 task_id（前端轮询查询）
4. 前端轮询查询任务状态
5. 任务完成后：
   - 下载结果图片（火山 URL 有效期 24 小时）
   - 生成缩略图
   - 上传到 OSS
   - 返回 OSS URL
```

### 4.7 超分倍数说明

超分通过 `resolution` 参数控制：
- `4k`: 输出约 4 倍放大（最大 4096 宽）
- `8k`: 输出约 8 倍放大（最大 8192 宽）

---

## 6. 任务状态枚举

| 状态 | 说明 |
|------|------|
| `pending` | 任务已提交，等待处理 |
| `generating` | 处理中 |
| `done` | 完成 |
| `failed` | 失败 |
| `not_found` | 任务不存在或已过期 |

---

## 7. 错误码处理

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| 50411 | 输入图片审核未通过 | 拒绝请求 |
| 50412 | 输入文本审核未通过 | 拒绝请求 |
| 50413 | 输入文本含敏感词 | 拒绝请求 |
| 50511 | 输出图片审核未通过 | 可重试 |
| 50429 | QPS 超限 | 等待后重试 |
| 50430 | 并发超限 | 等待后重试 |

---

## 8. 文件结构

```
app/
├── adapters/
│   └── vision/
│       ├── __init__.py
│       ├── base.py              # VisionAdapter 基类
│       ├── factory.py           # VisionFactory 工厂
│       ├── volc_ark_adapter.py # 方舟图片生成适配器
│       ├── volc_imagex_adapter.py # veImageX 超分适配器
│       └── dashscope_vl_adapter.py # 百炼视觉理解适配器
├── services/
│   └── vision_service.py        # 视觉服务层
├── api/
│   └── v1/
│       └── vision.py           # 视觉 API 路由
└── schemas/
    └── vision.py                # 视觉 Schema
```

**说明**: 任务轮询由前端负责（参见第4.6节流程），不需要服务端轮询服务。

---

## 9. Schema 定义

### 9.1 图片生成

```python
# ImageGenerateRequest
class ImageGenerateRequest(BaseModel):
    model: Optional[str] = "doubao-seedream-5-0-lite"
    prompt: str
    size: Optional[str] = "2048x2048"
    image: Optional[str]  # 参考图 URL
    watermark: Optional[bool] = True
    response_format: Optional[str] = "url"

# ImageGenerateResponse
class ImageResult(BaseModel):
    url: str
    thumbnail_url: str
    width: int
    height: int

class ImageGenerateResponse(BaseModel):
    task_id: str
    status: str
    images: List[ImageResult]
```

### 9.2 图片理解

```python
# ImageUnderstandRequest
class ImageUnderstandRequest(BaseModel):
    model: Optional[str] = "qwen-vl-plus"
    image_url: str
    question: str

# ImageUnderstandResponse
class ImageUnderstandResponse(BaseModel):
    answer: str
    usage: Usage
```

### 9.3 图像超分

```python
# ImageEnhanceRequest
class ImageEnhanceRequest(BaseModel):
    image_url: str
    resolution: Optional[str] = "4k"  # 4k, 8k

# ImageEnhanceResponse
class ImageEnhanceResponse(BaseModel):
    task_id: str
    status: str  # pending, generating, done, failed

# ImageEnhanceResultResponse
class ImageEnhanceResultResponse(BaseModel):
    task_id: str
    status: str
    image: Optional[ImageResult]
```

---

## 10. 依赖关系

```
api/vision.py (路由层)
    ↓
services/vision_service.py (服务层)
    ↓
adapters/vision/factory.py (工厂)
    ↓
adapters/vision/*_adapter.py (适配器)
    ↓
services/oss_service.py (OSS 上传)
services/thumbnail_service.py (缩略图生成)
    ↓
配置模块 (获取 API Keys)
```

---

## 11. 配置项（vision 分组）

| 配置键 | 说明 |
|--------|------|
| `volc_ark_api_key` | 方舟 API Key |
| `volc_ark_endpoint` | 方舟端点 |
| `volc_image_model` | 默认图片模型 |
| `volc_imagex_service_id` | veImageX 服务 ID |
| `volc_imagex_endpoint` | veImageX 端点 (`https://visual.volcengineapi.com`) |
