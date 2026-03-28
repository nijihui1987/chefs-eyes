# 向量模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 功能概述

向量模块用于存储图片标签的向量表示，支持通过文本检索相似图片。

### 主要用途

| 用途 | 说明 |
|------|------|
| 图库检索 | 通过标签文本检索对应图片 |
| 相似图片搜索 | 以文搜图 |

---

## 2. 技术选型

### 2.1 向量数据库

| 项目 | 值 |
|------|-----|
| 数据库 | Qdrant |
| 部署方式 | 嵌入式模式（内嵌 Python） |
| 端口 | 6333（默认） |

### 2.2 向量模型

| 项目 | 值 |
|------|-----|
| 模型 | 阿里百炼 `text-embedding-v2` |
| 维度 | 768 维 |
| 向量类型 | float32 |

---

## 3. 配置项（vector 分组）

| 配置键 | 类型 | 说明 |
|--------|------|------|
| `qdrant_path` | 普通 | Qdrant 数据存储路径 |
| `qdrant_port` | 普通 | Qdrant 端口，默认 6333 |
| `dashscope_embedding_api_key` | 加密 | 阿里百炼 API Key（用于 Embedding） |
| `dashscope_embedding_endpoint` | 普通 | Embedding 端点 |
| `dashscope_embedding_model` | 普通 | `text-embedding-v2` |

---

## 4. 向量存储结构

### 4.1 Point 结构

```json
{
  "id": "image_xxx",
  "vector": [0.1, 0.2, ...],
  "payload": {
    "image_id": "xxx",
    "image_url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/library/xxx.jpg",
    "tags": ["菜品", "中餐", "红烧肉"]
  }
}
```

### 4.2 集合配置

| 配置项 | 值 |
|--------|-----|
| 集合名称 | `image_library` |
| 向量维度 | 768 |
| 距离类型 | Cosine |

---

## 5. 集合管理接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /api/v1/vector/collections | 列出所有集合 | 管理员 |
| POST | /api/v1/vector/collections | 创建集合 | 管理员 |
| DELETE | /api/v1/vector/collections/{name} | 删除集合 | 管理员 |

### 5.1 列出集合

```
GET /api/v1/vector/collections
```

响应：
```json
{
  "collections": [
    {
      "name": "image_library",
      "vectors_count": 5000,
      "status": "green"
    }
  ]
}
```

### 5.2 创建集合

```
POST /api/v1/vector/collections
{
  "name": "image_library"
}
```

### 5.3 删除集合

```
DELETE /api/v1/vector/collections/{name}
```

---

## 6. 向量操作接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /api/v1/vector/upsert | 添加/更新向量 | 管理员 |
| POST | /api/v1/vector/delete | 删除向量 | 管理员 |
| POST | /api/v1/vector/search | 搜索向量 | 管理员 |

### 6.1 添加/更新向量

```
POST /api/v1/vector/upsert
{
  "collection": "image_library",
  "points": [
    {
      "id": "image_xxx",
      "vector": [0.1, 0.2, ...],
      "payload": {
        "image_id": "xxx",
        "image_url": "https://...",
        "tags": ["菜品", "中餐"]
      }
    }
  ]
}
```

### 6.2 删除向量

```
POST /api/v1/vector/delete
{
  "collection": "image_library",
  "ids": ["image_xxx", "image_yyy"]
}
```

批量删除：
```
POST /api/v1/vector/delete
{
  "collection": "image_library",
  "filter": {}  // 空 filter 表示删除所有
}
```

### 6.3 搜索向量

```
POST /api/v1/vector/search
{
  "collection": "image_library",
  "query": "红烧肉菜品",
  "limit": 10
}
```

响应：
```json
{
  "results": [
    {
      "id": "image_xxx",
      "score": 0.95,
      "payload": {
        "image_id": "xxx",
        "image_url": "https://...",
        "tags": ["菜品", "红烧肉", "中餐"]
      }
    }
  ]
}
```

---

## 7. 文件结构

```
app/
├── adapters/
│   └── vector/
│       ├── __init__.py
│       ├── base.py              # VectorAdapter 基类
│       └── qdrant_adapter.py    # Qdrant 适配器
├── services/
│   ├── vector_service.py       # 向量服务
│   └── embedding_service.py   # Embedding 服务（调用阿里百炼）
├── api/
│   └── v1/
│       └── vector.py          # 向量 API 路由
└── schemas/
    └── vector.py              # 向量 Schema
```

---

## 8. 依赖关系

```
api/vector.py (路由层)
    ↓
services/vector_service.py (服务层)
    ↓
adapters/vector/qdrant_adapter.py (Qdrant)
    ↓
services/embedding_service.py (Embedding)
    ↓
阿里百炼 API (text-embedding-v2)
```

---

## 9. 向量维度估算

| 项目 | 数值 |
|------|------|
| 图片数量 | ~5000 |
| 向量维度 | 768 维 |
| 每向量大小 | ~3KB |
| 总存储 | ~15MB |

存储量很小，完全满足需求。

---

## 10. 集合名称

默认集合名：`image_library`

如需多个集合，可扩展配置。
