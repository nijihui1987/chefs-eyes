# 状态机设计

## 基础状态

所有任务必须支持以下状态：

```
CREATED ──→ PENDING ──→ PROCESSING ──→ COMPLETED
                  │             │
                  └──→ FAILED ←─┘
                  │
                  └──→ CANCELLED
```

| 状态 | 说明 |
|------|------|
| CREATED | 任务已创建，数据写入 |
| PENDING | 排队中，等待处理 |
| PROCESSING | 处理中 |
| COMPLETED | 成功完成 |
| FAILED | 处理失败 |
| CANCELLED | 用户取消 |

## 智能成片步骤扩展

```
CREATED
    ↓
PENDING
    ↓
PROCESSING (recognizing)    ← 自动识别
    ↓
PROCESSING (matching)       ← 自动匹配
    ↓
PROCESSING (generating)     ← ⚠️ 需用户确认
    ↓
COMPLETED
```

## 数据模型

```typescript
interface Task {
  id: string
  plugin_id: string
  user_id: number

  // 基础状态
  status: 'CREATED' | 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'

  // 插件扩展
  step: string              // 当前步骤
  steps: string[]          // 步骤定义
  step_data: Record<string, any>  // 步骤数据
  step_history: StepHistory[]

  result?: any
  error?: string

  created_at: Date
  updated_at: Date
}

interface StepHistory {
  step: string
  entered_at: Date
  exited_at?: Date
  data?: any
}
```

## 用户确认机制

`matching → generating` 需要用户调用 `/confirm` 接口确认后才能推进。
