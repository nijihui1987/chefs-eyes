# 图库模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 功能概述

图库是用于向量检索的图片集合，管理员上传图片并打标签，用于后续的相似图片搜索。

### 主要用途

| 用途 | 说明 |
|------|------|
| 图片存储 | 存储管理员上传的图片 |
| 标签管理 | 对图片打标签（文本描述） |
| 向量索引 | 将标签向量化后存入向量数据库 |
| 预留检索 | 未来支持向量相似图片搜索 |

---

## 2. 图片处理流程

```
1. 上传图片到 OSS
2. [人工确认] 调用图像识别模型生成标签
3. [人工确认] 管理员审核/修改标签
4. [人工确认] 将标签向量化后存入向量数据库
```

**注意**：每一步都需要人工确认，不能自动执行。

---

## 3. 数据模型

### 3.1 Image

```python
class Image(BaseModel):
    id: str                    # UUID
    url: str                   # OSS 图片 URL
    tags: List[str] = []       # 标签数组
    vector_status: str          # 向量状态
    created_at: datetime
    updated_at: datetime
```

### 3.2 向量状态

| 状态 | 说明 |
|------|------|
| `pending` | 待处理 |
| `pending_tags` | 待生成标签 |
| `pending_vector` | 待向量化 |
| `ready` | 完成 |
| `failed` | 失败 |

---

## 4. API 端点

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /api/v1/library/images | 上传图片到图库 | 管理员 |
| GET | /api/v1/library/images | 获取图库图片列表 | 管理员 |
| GET | /api/v1/library/images/{id} | 获取图片详情 | 管理员 |
| PUT | /api/v1/library/images/{id} | 更新图片标签 | 管理员 |
| DELETE | /api/v1/library/images/{id} | 删除图片 | 管理员 |
| POST | /api/v1/library/images/{id}/generate-tags | 生成标签（调用图像识别） | 管理员 |
| POST | /api/v1/library/images/{id}/vectorize | 向量化标签 | 管理员 |

---

## 5. API 详情

### 5.1 上传图片到图库

```
POST /api/v1/library/images
Content-Type: multipart/form-data

file: <文件>
```

响应：
```json
{
  "id": "xxx",
  "url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/library/xxx.jpg",
  "tags": [],
  "vector_status": "pending_tags",
  "created_at": "2026-03-21T10:00:00Z"
}
```

### 5.2 获取图库图片列表

```
GET /api/v1/library/images
```

响应：
```json
{
  "images": [
    {
      "id": "xxx",
      "url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/library/xxx.jpg",
      "tags": ["菜品", "中餐", "红烧肉"],
      "vector_status": "ready",
      "created_at": "2026-03-21T10:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 5.3 获取图片详情

```
GET /api/v1/library/images/{id}
```

响应：
```json
{
  "id": "xxx",
  "url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/library/xxx.jpg",
  "tags": ["菜品", "中餐", "红烧肉"],
  "vector_status": "ready",
  "created_at": "2026-03-21T10:00:00Z",
  "updated_at": "2026-03-21T10:30:00Z"
}
```

### 5.4 更新图片标签

```
PUT /api/v1/library/images/{id}
{
  "tags": ["菜品", "川菜", "宫保鸡丁"]
}
```

### 5.5 删除图片

```
DELETE /api/v1/library/images/{id}
```

### 5.6 生成标签

```
POST /api/v1/library/images/{id}/generate-tags
```

响应：
```json
{
  "id": "xxx",
  "tags": ["菜品", "中餐", "宫保鸡丁"],
  "vector_status": "pending_vector"
}
```

### 5.7 向量化标签

```
POST /api/v1/library/images/{id}/vectorize
```

响应：
```json
{
  "id": "xxx",
  "tags": ["菜品", "中餐", "宫保鸡丁"],
  "vector_status": "ready"
}
```

---

## 6. 预留：向量检索接口

未来支持向量相似图片搜索。

```
POST /api/v1/library/search
{
  "query": "红烧肉菜品图片",
  "limit": 10
}
```

响应：
```json
{
  "results": [
    {
      "id": "xxx",
      "url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/library/xxx.jpg",
      "tags": ["菜品", "红烧肉", "中餐"],
      "score": 0.95
    }
  ]
}
```

---

## 7. 文件结构

```
app/
├── models/
│   └── library.py           # 图库数据模型
├── services/
│   ├── library_service.py   # 图库服务
│   └── vector_service.py   # 向量服务（预留）
├── repositories/
│   └── library_repository.py # 图库数据访问
├── api/
│   └── v1/
│       └── library.py      # 图库 API 路由
└── schemas/
    └── library.py          # 图库 Schema
```

---

## 8. 依赖关系

```
api/library.py (路由层)
    ↓
services/library_service.py (服务层)
    ↓
    ├── services/oss_service.py (文件存储)
    ├── adapters/vision/ (图像识别 - qwen-vl-plus)
    └── adapters/vector/ (向量存储 - 预留)
```

---

## 9. 标签管理

### 9.1 标签格式

```json
["菜品", "中餐", "红烧肉", "川菜"]
```

### 9.2 标签来源

| 来源 | 说明 |
|------|------|
| 图像识别模型自动生成 | 调用 qwen-vl-plus 分析图片内容 |
| 管理员手动输入 | 管理员可以添加、修改、删除标签 |

### 9.3 向量检索

- 标签文本通过文本嵌入模型向量化
- 存入向量数据库（Qdrant）预留
- 检索时用文本查询相似图片

---

## 10. 图像识别模型

使用阿里百炼视觉理解模型 `qwen-vl-plus` 生成图片标签。

### 提示词建议

```
请分析这张图片，提取3-5个关键词标签，用于图片检索。标签应该是简短的词语，如：菜品、风景、人物等。
```
