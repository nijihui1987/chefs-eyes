# 后端基础功能开发计划

**项目**: 餐饮视觉工作台后端
**日期**: 2026-03-21
**状态**: 规划中

## 目标

完成后端 5 个基础功能模块的开发：
1. 用户模块（完善）
2. 配置模块
3. LLM 模块
4. 视觉模型模块
5. 向量模块

---

## 模块 1: 用户模块（完善）

### 1.1 目标
完善现有用户模块，实现完整的权限管理系统。

### 1.2 待完成功能
- [ ] 完善 `get_current_user` 函数（auth.py:42）
- [ ] 完善 `require_admin` 角色验证（users.py:37-38）
- [ ] 添加角色枚举（admin, user, vip）
- [ ] 添加用户禁用/启用功能
- [ ] 添加修改密码功能

### 1.3 文件变更
- `app/core/security.py` - 添加角色验证函数
- `app/api/v1/auth.py` - 完善 get_current_user
- `app/api/v1/users.py` - 完善 require_admin
- `app/models/user.py` - 添加角色枚举
- `app/schemas/user.py` - 添加密码修改 Schema
- `app/services/user_service.py` - 添加修改密码方法

### 1.4 步骤
1. 添加角色验证工具函数
2. 完善 API 依赖注入
3. 创建密码修改 API
4. 添加数据库迁移脚本
5. 测试验证

---

## 模块 2: 配置模块

### 2.1 目标
建立系统配置管理，支持动态配置。

### 2.2 功能点
- [ ] 系统配置表设计
- [ ] 配置 CRUD API
- [ ] 配置分组（LLM、视觉模型、OSS 等）
- [ ] 敏感配置加密存储

### 2.3 文件变更
- `app/models/config.py` - 配置模型
- `app/schemas/config.py` - 配置 Schema
- `app/repositories/config_repository.py` - 配置仓库
- `app/services/config_service.py` - 配置服务
- `app/api/v1/config.py` - 配置 API
- `alembic/versions/002_add_system_config.py` - 迁移脚本

### 2.4 数据库设计
```sql
CREATE TABLE system_configs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    group_key VARCHAR(50) NOT NULL,      -- 配置分组: 'llm', 'vision', 'oss'
    config_key VARCHAR(100) NOT NULL,     -- 配置键
    config_value TEXT,                    -- 配置值
    description VARCHAR(255),             -- 描述
    is_encrypted BOOLEAN DEFAULT FALSE,   -- 是否加密
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY (group_key, config_key)
);
```

---

## 模块 3: LLM 模块

### 3.1 目标
封装多种大模型 API，建立统一的 LLM 调用接口。

### 3.2 支持的 Provider

#### 3.2.1 火山引擎百炼
- API: ` volcengine-java-sdk-billing`
- 用途: 对话、Embedding

#### 3.2.2 火山引擎方舟
- API: `volcengine-python-sdk[ark]`
- 用途: 图片生成（Seedream）

#### 3.2.3 阿里百炼
- API: `dashscope`
- 用途: 对话、Embedding、多模态

#### 3.2.4 Minimax LLM
- API: Minimax API
- 用途: 对话生成

### 3.3 架构设计

```
LLM Module
├── adapters/                    # 适配器层
│   ├── base.py                  # LLM 适配器基类
│   ├── volcengine_llm.py        # 火山引擎百炼
│   ├── volcengine_ark.py        # 火山引擎方舟
│   ├── dashscope.py             # 阿里百炼
│   └── minimax.py               # Minimax
├── services/
│   ├── llm_factory.py           # LLM 工厂（根据配置创建实例）
│   └── llm_service.py           # LLM 服务
└── api/
    └── llm.py                   # LLM API 路由
```

### 3.4 核心接口

```python
class LLMAdapter(ABC):
    """LLM 适配器基类"""

    @abstractmethod
    def chat(self, messages: list[dict], model: str, **kwargs) -> dict:
        """对话"""
        pass

    @abstractmethod
    def embedding(self, texts: list[str], model: str, **kwargs) -> list[list[float]]:
        """文本嵌入"""
        pass
```

### 3.5 文件变更
- `app/adapters/llm/__init__.py`
- `app/adapters/llm/base.py`
- `app/adapters/llm/volcengine_llm.py`
- `app/adapters/llm/volcengine_ark.py`
- `app/adapters/llm/dashscope.py`
- `app/adapters/llm/minimax.py`
- `app/services/llm_factory.py`
- `app/services/llm_service.py`
- `app/api/v1/llm.py`
- `requirements.txt` - 添加各 SDK 依赖

### 3.6 API 端点
- `POST /api/v1/llm/chat` - 对话
- `POST /api/v1/llm/embedding` - 文本嵌入
- `GET /api/v1/llm/models` - 获取可用模型列表

---

## 模块 4: 视觉模型模块

### 4.1 目标
封装图像相关的 AI 能力。

### 4.2 支持的 Provider

#### 4.2.1 火山引擎视觉
- API: `volcengine` Python SDK
- 用途: 图像增强、超分辨率

#### 4.2.2 火山引擎方舟
- API: `volcengine-python-sdk[ark]`
- 用途: 图片生成（Seedream）

#### 4.2.3 阿里云 OSS
- API: `oss2`
- 用途: 图片存储

### 4.3 架构设计

```
Vision Module
├── adapters/
│   ├── base.py                  # 视觉适配器基类
│   ├── volcengine_vision.py     # 火山视觉
│   └── volcengine_ark.py        # 火山方舟（图片生成）
├── services/
│   ├── vision_factory.py        # 视觉工厂
│   ├── vision_service.py        # 视觉服务
│   └── oss_service.py           # OSS 服务
└── api/
    ├── vision.py                # 视觉 API
    └── oss.py                   # OSS API
```

### 4.4 核心接口

```python
class VisionAdapter(ABC):
    """视觉适配器基类"""

    @abstractmethod
    def image_generation(self, prompt: str, **kwargs) -> dict:
        """图片生成"""
        pass

    @abstractmethod
    def image_enhance(self, image_url: str, **kwargs) -> dict:
        """图片增强"""
        pass
```

### 4.5 文件变更
- `app/adapters/vision/__init__.py`
- `app/adapters/vision/base.py`
- `app/adapters/vision/volcengine_vision.py`
- `app/adapters/vision/volcengine_ark.py`
- `app/services/vision_factory.py`
- `app/services/vision_service.py`
- `app/services/oss_service.py`
- `app/api/v1/vision.py`
- `app/api/v1/oss.py`
- `requirements.txt` - 添加视觉 SDK 依赖

### 4.6 API 端点
- `POST /api/v1/vision/generate` - 图片生成
- `POST /api/v1/vision/enhance` - 图片增强
- `POST /api/v1/oss/upload` - 文件上传
- `GET /api/v1/oss/{key}` - 文件访问

---

## 模块 5: 向量模块

### 5.1 目标
封装 Qdrant 向量数据库操作。

### 5.2 架构设计

```
Vector Module
├── adapters/
│   └── qdrant_adapter.py        # Qdrant 适配器
├── services/
│   └── vector_service.py        # 向量服务
└── api/
    └── vector.py                # 向量 API
```

### 5.3 核心接口

```python
class VectorAdapter(ABC):
    """向量适配器基类"""

    @abstractmethod
    def upsert(self, collection: str, vectors: list[dict], **kwargs) -> bool:
        """插入/更新向量"""
        pass

    @abstractmethod
    def search(self, collection: str, query_vector: list[float],
               top_k: int = 10, **kwargs) -> list[dict]:
        """向量检索"""
        pass

    @abstractmethod
    def delete(self, collection: str, ids: list[str], **kwargs) -> bool:
        """删除向量"""
        pass
```

### 5.4 文件变更
- `app/adapters/vector/__init__.py`
- `app/adapters/vector/qdrant_adapter.py`
- `app/services/vector_service.py`
- `app/api/v1/vector.py`
- `requirements.txt` - 添加 qdrant-client

### 5.5 API 端点
- `POST /api/v1/vector/upsert` - 插入向量
- `POST /api/v1/vector/search` - 搜索向量
- `DELETE /api/v1/vector/{id}` - 删除向量
- `GET /api/v1/vector/collections` - 获取集合列表

---

## 实施顺序

### Phase 1: 用户模块完善（1-2 天）
1. 完善角色验证
2. 添加密码修改功能
3. 添加数据库迁移

### Phase 2: 配置模块（1-2 天）
1. 设计配置表
2. 实现配置 CRUD
3. 实现配置加密

### Phase 3: LLM 模块（3-5 天）
1. 设计适配器架构
2. 实现火山引擎百炼适配器
3. 实现阿里百炼适配器
4. 实现 Minimax 适配器
5. 实现火山方舟适配器（图片生成）
6. 单元测试

### Phase 4: 视觉模型模块（3-5 天）
1. 实现 OSS 服务
2. 实现火山视觉适配器
3. 实现火山方舟适配器
4. 单元测试

### Phase 5: 向量模块（2-3 天）
1. 实现 Qdrant 适配器
2. 实现向量 CRUD API
3. 单元测试

---

## 里程碑

| 里程碑 | 内容 | 预计时间 |
|--------|------|---------|
| M1 | 用户模块完善完成 | Day 2 |
| M2 | 配置模块完成 | Day 4 |
| M3 | LLM 模块核心功能完成 | Day 9 |
| M4 | 视觉模型模块完成 | Day 14 |
| M5 | 向量模块完成 | Day 17 |

---

## 风险与挑战

1. **API 文档阅读量大**: 需要仔细阅读多个提供商文档
2. **SDK 兼容性**: 各种 SDK 之间可能有冲突
3. **配置管理**: 多环境配置（开发/测试/生产）

## 解决方案

1. 建立 API 文档阅读笔记
2. 使用适配器模式隔离 SDK
3. 使用 .env 管理多环境配置
