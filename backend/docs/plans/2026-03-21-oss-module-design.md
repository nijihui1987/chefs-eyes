# OSS 模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 功能概述

OSS（对象存储）模块用于存储和管理项目中的所有文件资源。

### 主要用途

| 用途 | 说明 |
|------|------|
| 用户上传的参考图 | 图生图时用户上传的图片 |
| AI 生成的图片 | 方舟生成的图片 |
| 缩略图 | 生成的 720P 缩略图 |
| 图库图片 | 管理员上传的图库图片 |

---

## 2. SDK 技术选型

| 项目 | 值 |
|------|-----|
| SDK | `alibabacloud-oss-python-sdk-v2` |
| 安装 | `pip install alibabacloud-oss-python-sdk-v2` |

---

## 3. 配置项（oss 分组）

| 配置键 | 类型 | 说明 |
|--------|------|------|
| `aliyun_access_key` | 加密 | Access Key ID |
| `aliyun_secret_key` | 加密 | Access Key Secret |
| `aliyun_bucket` | 普通 | Bucket 名称 |
| `aliyun_endpoint` | 普通 | `https://oss-cn-hangzhou.aliyuncs.com` |
| `aliyun_region` | 普通 | 区域：`oss-cn-hangzhou` |

---

## 4. 文件组织结构

```bash
bucket/
├── uploads/           # 用户上传
│   └── {user_id}/
│       └── {timestamp}_{filename}
├── generated/         # AI 生成
│   └── {user_id}/
│       └── {timestamp}_{task_id}.jpg
├── thumbnails/       # 缩略图
│   └── {user_id}/
│       └── {timestamp}_{task_id}_thumb.jpg
└── library/           # 图库图片
    └── {timestamp}_{filename}
```

---

## 5. 上传方法

| 方法 | 适用场景 | 文件大小 |
|------|----------|----------|
| `put_object_from_file` | 本地文件上传 | < 5GB |
| `Uploader` | 大文件分片上传 | 5GB - 48.8TB |

---

## 6. 访问控制

| 设置 | 值 |
|------|-----|
| 生成的文件 | 公开 URL |
| 上传的文件 | 公开 URL |

---

## 7. OSS 服务接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /api/v1/oss/upload | 上传文件 | 登录用户 |

### 7.1 上传请求

```json
POST /api/v1/oss/upload
{
  "folder": "uploads",      // 可选，默认 uploads
  "filename": "test.jpg"     // 可选，自动生成
}
```

### 7.2 上传响应

```json
{
  "url": "https://bucket.oss-cn-hangzhou.aliyuncs.com/uploads/user_id/1234567890_test.jpg",
  "path": "uploads/user_id/1234567890_test.jpg"
}
```

---

## 8. 文件结构

```
app/
├── services/
│   └── oss_service.py        # OSS 服务层
├── api/
│   └── v1/
│       └── oss.py           # OSS API 路由
└── schemas/
    └── oss.py                # OSS Schema
```

---

## 9. 依赖关系

```
api/oss.py (路由层)
    ↓
services/oss_service.py (服务层)
    ↓
阿里云 OSS SDK v2
    ↓
配置模块 (获取 Credentials)
```
