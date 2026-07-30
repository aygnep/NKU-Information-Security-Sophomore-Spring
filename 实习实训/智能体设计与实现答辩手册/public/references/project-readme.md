# 学习路径探索智能体

面向《智能体设计与实现》实验的 DeepAgents 项目。用户在浏览器填写目标、基础、时间和偏好，协调智能体委派两个子智能体，通过工具链校验路径，并在不同会话之间记住学习者的历史目标与偏好。

## 核心能力

- **DeepAgents 子智能体**：`create_deep_agent` 注册 `profile-analyst` 和 `path-planner`，由主智能体通过 `task` 工具委派。
- **工具链**：跨会话记忆读取 → 时间预算 → 路径结构校验 → 记忆写入。
- **跨会话记忆**：LangGraph `SqliteStore` 按 `learner_id` 隔离长期记忆，`SqliteSaver` 按 `conversation_id` 保留同一会话状态。
- **可观测演示**：网页逐步显示决策摘要、子智能体委派、工具名称、输入/输出和记忆命中。
- **隐私边界**：只展示可审计的决策依据，不记录或暴露模型私有思维链。
- **双模式**：`mock` 可无网络稳定展示；`deepagents` 运行真实模型、子智能体与工具调用。

## 系统流程

```text
浏览器输入
   │
   ▼
DeepAgents Coordinator
   ├── recall_learner_memory ───────┐
   ├── task(profile-analyst)                 │
   │      └─ calculate_time_budget          │ SQLite Store
   ├── task(path-planner)                   │ 跨会话记忆
   │      └─ validate_learning_path         │
   └── remember_learning_session ──────┘
   │
   ▼
结构化画像 + 三阶段路径 + 可审计执行轨迹
```

## 目录

```text
app/agents.py          DeepAgents 组装、子智能体、工具链和 mock 运行时
app/memory.py          LangGraph SQLite 跨会话记忆
app/observability.py   可审计执行事件
app/validator.py       阶段数、任务、检查点和时长校验
app/schemas.py         API、记忆、轨迹和智能体结构化输出
app/main.py            FastAPI 页面、路径 API 和记忆查询 API
app/static/index.html  演示界面
tests/                 工具链、API、跨会话记忆和两组实验用例
```

## 运行

```bash
cd learning_path_agent
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

浏览器访问 <http://127.0.0.1:8000>。默认 `AGENT_MODE=mock`，适合课堂无网络演示。

## 真实 DeepAgents 模式

在 `.env` 中设置：

```env
AGENT_MODE=deepagents
OPENAI_API_KEY=你的密钥
OPENAI_MODEL=gpt-4o-mini
```

该模式实际创建 Deep Agent，主智能体用 `task` 委派子智能体并执行四个自定义工具。如使用兼容端点，再填写 `OPENAI_BASE_URL`。

## 跨会话记忆演示

1. 保持页面中的 `learner_id` 不变，使用“用例 1·Python”生成第一次路径。
2. 点击“新会话”或“用例 2·机器学习”，保持 `learner_id` 不变、更换 `conversation_id`。
3. 第二次结果会显示历史目标与偏好，并在新路径中加入衔接任务。

也可查询 `GET /api/memory/{learner_id}` 查看持久化摘要。

## 测试

```bash
.venv/bin/python -m pytest -q
```

当前覆盖 11 个测试：两组典型输入、DeepAgents 组装参数、子智能体/工具轨迹、路径校验、API 输入约束、记忆查询、跨会话回忆和幂等写入。

## LangSmith（可选）

DeepAgents 基于 LangGraph，设置 `LANGSMITH_TRACING=true`、`LANGSMITH_API_KEY` 和 `LANGSMITH_PROJECT` 即可记录主智能体、子智能体、工具调用和响应时间。

## 提交注意

仅提交源码、测试、报告、截图、`requirements.txt` 和 `.env.example`。不要打包 `.env`、`.venv`、`data/`、`__pycache__`、`.pytest_cache` 或 `.DS_Store`。
