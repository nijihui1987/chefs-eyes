# 背景图初始化工具 (init_backgrounds)

将背景图信息导入向量数据库（Qdrant）和 MySQL 数据库。

## 功能

1. 读取 JSON 文件（包含 id、image_url、description）
2. 创建 Qdrant collection（如不存在）
3. 将 description 文本向量化后存入 Qdrant
4. 将背景图元数据存入 MySQL

## 输入 JSON 格式

```json
[
  {
    "id": "bg_001",
    "image_url": "https://nijihui.oss-cn-hangzhou.aliyuncs.com/masterpiece/backgrounds/xxx.jpg",
    "description": "中式宴客硬菜风格，深色背景，突出菜品..."
  },
  {
    "id": "bg_002",
    "image_url": "https://...",
    "description": "..."
  }
]
```

## 环境变量

需要配置以下环境变量（或 .env 文件）：

```bash
# 数据库
DATABASE_URL=mysql+pymysql://...

# Qdrant 向量数据库
QDRANT_HOST=localhost
QDRANT_PORT=6333

# 阿里百炼（用于 Embedding）
DASHSCOPE_EMBEDDING_API_KEY=your_api_key
DASHSCOPE_EMBEDDING_ENDPOINT=https://dashscope.aliyuncs.com/compatible-mode/v1
```

## 使用方法

```bash
# 基本用法
python tools/init_backgrounds/init_backgrounds.py \
    --input ./backgrounds.json

# 指定 collection 名称
python tools/init_backgrounds/init_backgrounds.py \
    --input ./backgrounds.json \
    --collection backgrounds

# 删除已存在的 collection 后重新创建
python tools/init_backgrounds/init_backgrounds.py \
    --input ./backgrounds.json \
    --drop
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input`, `-i` | 输入 JSON 文件路径 | 必需 |
| `--collection`, `-c` | Qdrant collection 名称 | backgrounds |
| `--drop` | 删除已存在的 collection 后重新创建 | False |

## 数据库表结构

```sql
CREATE TABLE background_images (
    id VARCHAR(50) PRIMARY KEY COMMENT '图片编号',
    image_url TEXT NOT NULL COMMENT 'OSS 图片 URL',
    description TEXT NOT NULL COMMENT 'LLM 生成的描述文本',
    vector_id VARCHAR(100) COMMENT 'Qdrant 向量 ID',
    vector_status VARCHAR(20) DEFAULT 'pending' COMMENT '向量状态',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Qdrant Collection 结构

```
Collection: backgrounds
Vector: 768 维（text-embedding-v2）
Distance: COSINE

Payload:
  - image_url: 图片 URL
  - description: 描述文本
```

## 工作流程

1. 加载 JSON 文件
2. 初始化 Qdrant collection（创建或复用）
3. 导入数据到 MySQL
4. 将每条 description 向量化并存入 Qdrant
5. 更新 MySQL 中的向量状态为 completed

## 注意事项

1. 重复的 ID 会被跳过
2. 向量化使用 text-embedding-v2 模型（768维）
3. 向量化失败不会中断整个过程
