# LLM 模块详细设计

**日期**: 2026-03-21
**状态**: 已确认

---

## 1. 功能范围

| 功能 | 状态 | 说明 |
|------|------|------|
| 对话补全 (chat) | ✅ | 核心功能 |
| 流式对话 (stream) | ❌ | 暂不需要 |
| functions/tools 调用 | ❌ | 暂不需要 |
| system 默认角色 | ✅ | 预留支持 |
| Embedding | ❌ | 暂不需要 |

---

## 2. 供应商与模型

| 供应商 | 模型 ID | 最大 Token | 说明 |
|--------|---------|-----------|------|
| volc | `doubao-pro-32k` | 32768 | 火山引擎豆包 |
| dashscope | `qwen-plus` | 131072 | 阿里百炼千问 |
| minimax | `MiniMax-M2.7-highspeed` | 32768 | Minimax |

**模型 ID 格式**：`{provider}:{model}`，如 `volc:doubao-pro-32k`

**Minimax 特殊说明**：
- Base URL: `https://api.minimaxi.com/anthropic`
- 使用 Anthropic SDK 兼容格式

**max_tokens 默认值**：`min(8000, 模型最大token * 0.25)`

---

## 3. API 端点

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /api/v1/llm/chat | 对话补全 | 登录用户 |
| GET | /api/v1/llm/models | 获取可用模型列表 | 登录用户 |
| GET | /api/v1/llm/providers | 获取供应商列表 | 登录用户 |
| GET | /api/v1/llm/health | 健康检查（所有供应商） | 登录用户 |
| GET | /api/v1/llm/health/{provider} | 单个供应商健康检查 | 登录用户 |

---

## 4. Chat 接口

### 4.1 请求格式

```json
POST /api/v1/llm/chat
{
  "model": "volc:doubao-pro-32k",  // 必填
  "messages": [
    {"role": "system", "content": "你是一个有用的助手"},
    {"role": "user", "content": "你好"}
  ],
  "temperature": 0.7,    // 可选，默认 0.7
  "max_tokens": 2000     // 可选，默认 2000
}
```

### 4.2 响应格式

```json
{
  "id": "chatcmpl-xxx",
  "model": "volc:doubao-pro-32k",
  "choices": [
    {
      "message": {"role": "assistant", "content": "你好！有什么可以帮助你的吗？"},
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 25,
    "completion_tokens": 15,
    "total_tokens": 40
  }
}
```

### 4.3 错误响应

```json
{
  "error": {
    "code": "PROVIDER_ERROR",
    "message": "供应商 API 调用失败",
    "provider": "volc",
    "details": "具体的错误信息"
  }
}
```

---

## 5. 获取模型列表

```json
GET /api/v1/llm/models
{
  "models": [
    {"id": "volc:doubao-pro-32k", "provider": "volc", "name": "豆包 Pro 32K"},
    {"id": "dashscope:qwen-plus", "provider": "dashscope", "name": "千问 Plus"},
    {"id": "minimax:MiniMax-M2.7-highspeed", "provider": "minimax", "name": "Minimax M2.7-highspeed"}
  ]
}
```

---

## 6. 获取供应商列表

```json
GET /api/v1/llm/providers
{
  "providers": [
    {"id": "volc", "name": "火山引擎", "status": "active"},
    {"id": "dashscope", "name": "阿里百炼", "status": "active"},
    {"id": "minimax", "name": "Minimax", "status": "active"}
  ]
}
```

---

## 7. 健康检查

### 7.1 所有供应商健康检查

```json
GET /api/v1/llm/health
{
  "providers": [
    {"id": "volc", "name": "火山引擎", "status": "healthy", "latency_ms": 120},
    {"id": "dashscope", "name": "阿里百炼", "status": "healthy", "latency_ms": 85},
    {"id": "minimax", "name": "Minimax", "status": "unhealthy", "error": "Invalid API Key"}
  ]
}
```

### 7.2 单个供应商健康检查

```json
GET /api/v1/llm/health/volc
{
  "id": "volc",
  "name": "火山引擎",
  "status": "healthy",
  "latency_ms": 120
}
```

---

## 8. 文件结构

```
app/
├── adapters/
│   └── llm/
│       ├── __init__.py
│       ├── base.py              # LLMAdapter 基类，ChatMessage/ChatResponse 数据类
│       ├── factory.py           # LLMFactory 工厂类
│       ├── volc_adapter.py      # 火山引擎适配器
│       ├── dashscope_adapter.py # 阿里百炼适配器（格式转换）
│       └── minimax_adapter.py   # Minimax 适配器
├── services/
│   └── llm_service.py           # LLM 服务层
├── api/
│   └── v1/
│       └── llm.py               # LLM API 路由
└── schemas/
    └── llm.py                    # LLM Schema (ChatRequest, ChatResponse 等)
```

---

## 9. 适配器设计

### 9.1 基础接口

```python
class LLMAdapter(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: List[ChatMessage],
        model: str,
        **kwargs
    ) -> ChatResponse:
        """对话补全"""

    @abstractmethod
    def get_provider_id(self) -> str:
        """获取供应商 ID"""

    @abstractmethod
    def get_default_max_tokens(self, model: str) -> int:
        """获取模型默认最大 token 数"""

    @abstractmethod
    async def health_check(self) -> HealthStatus:
        """健康检查"""
```

### 9.2 路由逻辑

```
请求 model: "volc:doubao-pro-32k"
    ↓
解析前缀: "volc"
    ↓
LLMFactory.get_adapter("volc") → VolcAdapter
    ↓
调用 adapter.chat()
    ↓
返回统一 ChatResponse 格式
```

### 9.3 阿里百炼格式转换

百炼 API 请求格式不同，需要转换：

```python
# 百炼请求格式
{
  "model": "qwen-plus",
  "input": {"messages": [...]},
  "parameters": {
    "result_format": "message",
    "temperature": 0.7,
    "max_tokens": 2000
  }
}

# 百炼响应格式转换
{
  "output": {"choices": [...]},
  "usage": {...}
}
# 转换为统一 ChatResponse 格式
```

---

## 10. 错误处理

| 错误类型 | HTTP 状态码 | 说明 |
|----------|-------------|------|
| INVALID_MODEL | 400 | 模型 ID 格式错误或不支持 |
| PROVIDER_ERROR | 502 | 供应商 API 调用失败 |
| AUTH_ERROR | 401 | API Key 无效 |
| RATE_LIMIT | 429 | 请求频率超限 |
| PARSE_ERROR | 500 | 响应解析失败 |

**降级策略**：暂不实现，调用失败直接返回错误信息。

---

## 11. Schema 定义

```python
# ChatRequest
class ChatRequest(BaseModel):
    model: str  # 格式: "provider:model"
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None

# ChatMessage
class ChatMessage(BaseModel):
    role: str  # system/user/assistant
    content: str

# ChatResponse
class ChatResponse(BaseModel):
    id: str
    model: str
    choices: List[Choice]
    usage: Usage

# Choice
class Choice(BaseModel):
    message: ChatMessage
    finish_reason: str

# Usage
class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
```

---

## 12. 依赖关系

```
api/llm.py (路由层)
    ↓
services/llm_service.py (服务层)
    ↓
adapters/llm/factory.py (工厂)
    ↓
adapters/llm/*_adapter.py (适配器)
    ↓
配置模块 (获取 API Keys)
```
