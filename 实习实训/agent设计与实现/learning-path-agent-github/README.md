# 学习路径探索智能体

面向《智能体设计与实现》课程实验的多智能体项目。用户在浏览器中填写学习目标、当前基础、可用时间与学习偏好，系统会生成一条可执行的三阶段学习路径，并在不同会话之间保留学习者的历史目标和偏好。

项目提供两种运行模式：

- `mock`：默认模式，无需网络和 API Key，可稳定演示完整业务流程。
- `deepagents`：真实调用 DeepAgents、OpenAI 模型、子智能体和工具链。

> 老师首次审查时建议先使用默认 `mock` 模式。完成安装后即可运行，不需要注册外部服务或配置密钥。

![项目运行页面](docs/screenshots/01_python_first_session.png)

## 项目能力

- 使用协调智能体组织“记忆读取—画像分析—路径规划—结构校验—记忆写入”流程。
- 注册 `profile-analyst` 和 `path-planner` 两个专用子智能体。
- 提供时间预算、路径校验和跨会话记忆等确定性工具。
- 使用 LangGraph SQLite Store 按学习者隔离长期记忆。
- 使用 Pydantic 保证 API 输入和智能体输出结构稳定。
- 在页面展示可审计的决策摘要、子智能体委派和工具调用，不展示模型私有思维链。
- 提供离线演示模式、真实 DeepAgents 模式和 11 项自动化测试。

## 系统流程

```text
浏览器表单
    │
    ▼
FastAPI /api/learning-path
    │
    ▼
Coordinator
    ├── recall_learner_memory
    ├── task(profile-analyst)
    │      └── calculate_time_budget
    ├── task(path-planner)
    │      └── validate_learning_path
    └── remember_learning_session
    │
    ├── SQLite Store：跨会话长期记忆
    └── SQLite Saver：同一会话检查点
    │
    ▼
画像 + 三阶段学习路径 + 可审计执行轨迹
```

## 目录结构

```text
.
├── app/
│   ├── agents.py          # 协调器、子智能体、工具链和双运行模式
│   ├── main.py            # FastAPI 应用与接口
│   ├── memory.py          # SQLite 跨会话记忆
│   ├── observability.py   # 可审计执行事件
│   ├── schemas.py         # Pydantic 输入输出模型
│   ├── validator.py       # 路径结构与时间预算校验
│   └── static/index.html  # 本地演示页面
├── tests/                 # 自动化测试
├── docs/
│   ├── screenshots/       # 运行截图
│   └── 实验说明.md         # 完整实验报告
├── .env.example           # 环境变量示例，不含真实密钥
├── .gitignore
├── requirements.txt
└── README.md
```

## 环境要求

- Python 3.11～3.14
- macOS、Linux 或 Windows
- 默认模式无需网络和 API Key

本项目已在 Python 3.14.6 下完成测试。

## 快速运行

### 1. 创建虚拟环境

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell：

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. 安装依赖

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. 创建本地配置

macOS / Linux：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

`.env.example` 默认设置为 `AGENT_MODE=mock`，无需填写任何密钥。

### 4. 启动项目

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

浏览器访问：

- 项目页面：<http://127.0.0.1:8000>
- FastAPI 接口文档：<http://127.0.0.1:8000/docs>

终端按 `Control + C` 停止服务。

## 运行测试

```bash
python -m pytest -q
```

预期结果：

```text
11 passed
```

测试不会发起真实 OpenAI API 请求，覆盖以下内容：

- 子智能体名称、受限工具集和 DeepAgents 组装参数。
- 两组典型学习目标及其领域化输出。
- 三阶段结构和总时间预算约束。
- FastAPI 正常响应与无效输入校验。
- 跨会话记忆、学习者隔离和幂等写入。

## 真实 DeepAgents 模式

默认 `mock` 模式用于无网络稳定演示；它会复现相同的协调顺序、工具事件和结构化输出，但不会调用模型。若要审查真实框架运行，可在本地 `.env` 中：

1. 将 `AGENT_MODE` 改为 `deepagents`。
2. 填写自己已有的 `OPENAI_API_KEY`。
3. 按需设置 `OPENAI_MODEL`；兼容端点还可设置 `OPENAI_BASE_URL`。
4. 重新启动 Uvicorn 服务。

真实模式会创建 Deep Agent，由主智能体通过 `task` 委派两个子智能体，并执行四个自定义工具。请勿将包含真实密钥的 `.env` 提交到 GitHub。

所选模型需要支持工具调用和结构化输出。第三方兼容端点的速度与能力可能不同；可通过 `OPENAI_TIMEOUT_SECONDS`、`OPENAI_MAX_RETRIES` 和 `DEEPAGENTS_RECURSION_LIMIT` 控制等待与循环上限。

## 演示跨会话记忆

1. 保持页面中的 `learner_id` 不变，使用“用例 1·Python”生成第一次路径。
2. 点击“新会话”或选择“用例 2·机器学习”，保持 `learner_id` 不变并更换 `conversation_id`。
3. 第二次结果会显示历史目标与偏好，并在新路径中加入衔接任务。
4. 也可访问 `GET /api/memory/{learner_id}` 查看持久化记忆摘要。

![跨会话记忆命中](docs/screenshots/02_ml_new_session_memory_hit.png)

![工具调用轨迹](docs/screenshots/02_toolchain_trace.png)

## 数据与安全

- `.env`、SQLite 数据库、虚拟环境、缓存和本地输出均已加入 `.gitignore`。
- 所有运行数据默认写入本地 `data/`，首次启动时自动创建。
- `learner_id` 用于隔离不同学习者的长期记忆。
- 页面只展示可审核的决策依据和工具摘要，不记录或返回模型私有思维链。

更完整的设计、实现与实验结果见 [docs/实验说明.md](docs/实验说明.md)。
