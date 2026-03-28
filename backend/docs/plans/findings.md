# 研究发现

**项目**: 餐饮视觉工作台后端
**日期**: 2026-03-21

---

## 1. 现有代码分析

### 1.1 项目结构
```
backend/
├── app/
│   ├── api/v1/              # API 路由层
│   ├── core/                # 核心配置
│   ├── models/              # 数据库模型
│   ├── schemas/             # Pydantic Schema
│   ├── services/            # 业务逻辑层
│   ├── repositories/        # 数据访问层
│   └── main.py              # FastAPI 入口
├── alembic/                 # 数据库迁移
├── docs/                    # 文档
├── requirements.txt
├── .env.example
└── CLAUDE.md
```

### 1.2 技术栈
- FastAPI 0.109.0
- SQLAlchemy 2.0+
- PyMySQL
- Alembic
- JWT (python-jose)
- Loguru

### 1.3 现有数据库模型
- `User` 模型：id, username, email, password_hash, role, is_active, created_at, updated_at

---

## 2. LLM Provider 研究

### 2.1 火山引擎百炼
- **SDK**: ` volcengine-java-sdk-billing` 或 Python SDK
- **API 文档**: 需要访问火山引擎官方文档
- **主要功能**: 对话、Embedding
- **认证方式**: API Key

### 2.2 火山引擎方舟（Ark）
- **SDK**: `volcengine-python-sdk[ark]`
- **API 文档**: 需要访问火山引擎官方文档
- **主要功能**: 图片生成（Seedream 模型）
- **参数**: `extra_body` 传递 `aspect_ratio: "4:3"`

### 2.3 阿里百炼
- **SDK**: `dashscope`
- **API 文档**: https://help.aliyun.com/zh/dashscope/
- **主要功能**: 对话、Embedding、多模态
- **认证方式**: API Key

### 2.4 Minimax LLM
- **API**: Minimax API
- **主要功能**: 对话生成
- **认证方式**: API Key

---

## 3. 向量数据库研究

### 3.1 Qdrant
- **Python Client**: `qdrant-client`
- **部署方式**: Docker、本地、二进制
- **特点**:
  - Rust 实现，性能好
  - 支持过滤条件
  - gRPC 和 REST API
  - 分布式支持

### 3.2 备选方案对比

| 特性 | Qdrant | Milvus | Chroma |
|------|--------|--------|--------|
| 性能 | 高 | 高 | 中 |
| 部署复杂度 | 低 | 高 | 低 |
| Python 支持 | 完善 | 完善 | 完善 |
| 分布式 | 支持 | 支持 | 不支持 |

**选择 Qdrant 的原因**: 性能好，Rust 实现，部署相对简单。

---

## 4. 适配器模式设计

### 4.1 为什么用适配器模式
- 隔离不同 SDK 的差异
- 统一接口方便调用
- 便于测试和替换

### 4.2 LLM 适配器接口设计
```python
class LLMAdapter(ABC):
    @abstractmethod
    def chat(self, messages, model, **kwargs) -> ChatResponse

    @abstractmethod
    def embedding(self, texts, model, **kwargs) -> EmbeddingResponse
```

### 4.3 工厂模式
```python
class LLMFactory:
    @staticmethod
    def create(provider: str) -> LLMAdapter:
        providers = {
            "volcengine": VolcengineLLMAdapter,
            "dashscope": DashScopeAdapter,
            "minimax": MinimaxAdapter,
        }
        return providers[provider]()
```

---

## 5. 配置管理设计

### 5.1 配置分组
- `llm` - LLM 相关配置
- `vision` - 视觉模型配置
- `oss` - 阿里云 OSS 配置
- `vector` - 向量数据库配置
- `system` - 系统配置

### 5.2 敏感配置加密
- 使用 AES 或类似算法加密
- 存储加密后的值
- 运行时解密

---

## 6. 待研究问题

- [ ] 火山引擎百炼 Python SDK 具体 API
- [ ] 火山引擎方舟 Python SDK 详细参数
- [ ] 阿里百炼 dashscope 最新 API
- [ ] Minimax API 认证方式
- [ ] Qdrant 集合设计和索引策略
