# 工具集 (tools)

本目录包含后端维护工具。

## 目录结构

```
tools/
├── batch_recognize/      # 批量识别工具
│   ├── batch_recognize.py
│   └── README.md
├── init_backgrounds/      # 背景图初始化工具
│   ├── init_backgrounds.py
│   └── README.md
└── README.md              # 本文档
```

## 工具列表

### 1. batch_recognize - 批量识别工具

批量上传图片到 OSS 并调用 LLM 识别生成描述。

**输入**：本地图片文件夹
**输出**：JSON 文件（id + image_url + description）

**详细文档**：[batch_recognize/README.md](batch_recognize/README.md)

### 2. init_backgrounds - 背景图初始化工具

将背景图信息导入向量数据库和 MySQL。

**输入**：JSON 文件（包含 id、image_url、description）
**输出**：Qdrant 向量数据 + MySQL 记录

**详细文档**：[init_backgrounds/README.md](init_backgrounds/README.md)

## 使用前提

1. 确保 MySQL 数据库已启动并完成迁移
2. 确保 Qdrant 向量数据库已启动
3. 确保 OSS 配置正确
4. 确保百炼 API Key 已配置

## 常见问题

### Q: 工具运行时提示找不到模块
A: 确保从项目根目录运行，或将项目根目录添加到 PYTHONPATH：

```bash
export PYTHONPATH=/path/to/project/backend:$PYTHONPATH
```

### Q: 向量化失败
A: 检查 DASHSCOPE_EMBEDDING_API_KEY 是否正确配置。

### Q: OSS 上传失败
A: 检查 ALIYUN_* 相关环境变量是否正确。
