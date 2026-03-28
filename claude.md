# Chef's Eyes (主厨相机)

## 一、项目概述
  
**主厨相机** 是一个面向餐饮品牌的 AI 视觉工作台，采用插件化架构设计。
**重要** 全程用中文沟通
**重要** 本目录下对话禁止进行代码修改，代码工作全部分发到只对话或者子代理(subAgent)

## 二、工作流编排 (Workflow Orchestration)

### 1. 默认规划模式 (Plan Node Default)
* 对于**任何非琐碎任务**（涉及 3 个以上步骤或架构决策），必须进入规划模式。
* 如果执行过程中出现偏差，立即**停止并重新规划** —— 不要盲目推进。
* 规划模式不仅用于构建，也应包含**验证步骤**。
* 预先编写详细的技术规格说明（Specs），以减少歧义。

### 2. 子代智能体策略 (Subagent Strategy)
* 大量使用子代智能体（Subagents）以保持主上下文窗口（Context Window）的整洁。
* 将研究、探索和并行分析任务下放给子代智能体。
* 面对复杂问题，通过子代智能体投入更多算力。
* 每个子代智能体仅负责**单一任务**，以确保执行专注度。

### 3. 自我进化循环 (Self-Improvement Loop)
* 在收到用户的**任何纠正**后：立即将模式更新至 `tasks/lessons.md`。
* 为自己编写规则，防止犯同样的错误。
* 残酷地迭代这些经验教训，直到错误率下降。
* 在项目会话开始时，回顾相关项目的历史经验。

### 4. 完成前验证 (Verification Before Done)
* 在没有证明代码可行之前，严禁标记任务为完成。
* 相关时，对比主分支（Main）与当前修改后的行为差异（Diff）。
* 自省问询：“**一位资深/首席工程师（Staff Engineer）会批准这个改动吗？**”
* 运行测试、检查日志，并演示结果的正确性。

### 5. 追求优雅（平衡感）(Demand Elegance - Balanced)
* 对于非琐碎的改动：停下来思考“是否有更优雅的实现方式？”
* 如果修补方案感觉很“脏”（Hacky）：结合当前已知的所有信息，重新实现优雅的解决方案。
* **简单明显的修复可跳过此步** —— 不要过度工程化。
* 在提交工作前，先对自己代码发起挑战。

### 6. 自主 Bug 修复 (Autonomous Bug Fixing)
* 收到 Bug 报告时：直接修复它，不要请求“手把手”指导。
* 定位日志、错误信息或失败的测试用例 —— 然后解决它们。
* 要求实现对用户**零上下文切换**（不干扰用户）。
* 主动修复失败的 CI 测试，无需等待指令。


## 三、任务管理 (Task Management)

1.  **规划先行 (Plan First)**：将计划写入 `tasks/todo.md`，包含可勾选的任务项。
2.  **核对计划 (Verify Plan)**：在开始执行前进行检查确认。
3.  **跟踪进度 (Track Progress)**：随进度同步标记已完成项。
4.  **解释变更 (Explain Changes)**：在每一步提供高层级的概要说明。
5.  **记录结果 (Document Results)**：在 `tasks/todo.md` 中添加评审章节。
6.  **沉淀经验 (Capture Lessons)**：被纠正后及时更新 `tasks/lessons.md`。


## 四、技术栈
  
| 层 | 技术 |

|----|------|

| 前端 | Vue 3 + TypeScript + Vite |

| 后端 | FastAPI + SQLAlchemy + MySQL |

| 认证 | JWT (Access Token + Refresh Token) |

  
## 五、 架构特点
- **插件化架构** - 功能可独立插拔
- **状态机驱动** - 固定状态机 + 插件可扩展步骤
- **任务队列** - 所有功能统一的任务创建/轮询/结果模式

## 六、核心原则
1. 基础框架层（用户、账务、任务队列）必须严密可靠
2. 插件之间共享基础设施但互不干扰
3. 账务系统与任务队列深度整合
4. 模型 API 是系统级资产，插件只调用输入输出
5. * **简约至上 (Simplicity First)**：让每一次改动尽可能简单。影响的代码范围越小越好。
6. * **拒绝懒惰 (No Laziness)**：寻找根本原因（Root Causes）。不接受临时补丁。执行高级开发人员的标准。
7. * **最小化影响 (Minimal Impact)**：改动应仅触及必要部分。严防引入新 Bug。

  
## 七、文档索引

详细设计文档见 `claudeManage/` 目录：
| 文档 | 内容 |
|------|------|
| `claudeManage/PRD.md` | 产品需求文档 |
| `claudeManage/indices/01-architecture.md` | 分层架构 |
| `claudeManage/indices/02-api-design.md` | API 路由设计 |
| `claudeManage/indices/03-state-machine.md` | 状态机设计 |
| `claudeManage/indices/04-repository.md` | 仓库结构 |
| `claudeManage/indices/05-implementation.md` | 实现计划 |

## 八、状态机

```

CREATED → PENDING → PROCESSING → COMPLETED

↓ ↓

FAILED CANCELLED

```
智能成片扩展：`recognizing → matching → generating`

  

## CLI 命令
```bash

# 后端启动

cd backend && source venv/bin/activate

uvicorn app.main:app --host 0.0.0.0 --port 8001

# 前端启动
cd frontend && npm run dev

```

## 开发规范

1. 所有 API 遵循 `/api/core/*` 或 `/api/plugins/{plugin}/*` 格式
2. 插件必须实现状态机接口
3. 数据库使用 Alembic 迁移
4. 代码修改后更新相关文档