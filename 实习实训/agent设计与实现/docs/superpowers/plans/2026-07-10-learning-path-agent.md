# 学习路径探索智能体 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 localhost 提供一个可配置 OpenAI 的最小学习路径多 Agent 应用，并在无密钥时支持 mock 演示。

**Architecture:** 在 `learning_path_agent` 中建立独立 FastAPI 应用。协调器串行委派诊断与路径规划两个子智能体，随后调用本地路径校验器；模型适配器隔离 OpenAI 与 mock 实现，前端只调用一个 JSON 接口。

**Tech Stack:** Python 3.11、FastAPI、Uvicorn、Pydantic、OpenAI Python SDK、pytest、httpx。

---

## 文件结构

- `learning_path_agent/app/schemas.py`：请求、画像、路径、响应 Pydantic 模型。
- `learning_path_agent/app/validator.py`：学习路径结构与时长预算校验。
- `learning_path_agent/app/agents.py`：mock/OpenAI 适配器及协调器、两个子智能体。
- `learning_path_agent/app/main.py`：FastAPI 页面和 API 路由。
- `learning_path_agent/app/static/index.html`：本地单页表单与结果展示。
- `learning_path_agent/tests/`：单元与接口测试。
- `learning_path_agent/.env.example`、`requirements.txt`、`README.md`：运行及密钥配置说明。

### Task 1: 建立数据模型与路径校验器

**Files:**
- Create: `learning_path_agent/tests/test_validator.py`
- Create: `learning_path_agent/app/__init__.py`
- Create: `learning_path_agent/app/schemas.py`
- Create: `learning_path_agent/app/validator.py`

- [x] **Step 1: 写出失败测试**

```python
from app.schemas import LearningPath, Phase
from app.validator import validate_path


def test_rejects_a_path_without_three_phases():
    path = LearningPath(title="Python", phases=[Phase(title="基础", objective="会变量", hours=4, tasks=["阅读"], checkpoint="完成练习")])
    assert "三个阶段" in validate_path(path, hours_per_week=3)
```

- [x] **Step 2: 运行测试确认失败**

Run: `cd learning_path_agent && pytest tests/test_validator.py -q`

Expected: FAIL，原因是 `app.schemas` 或 `app.validator` 尚不存在。

- [x] **Step 3: 实现最小模型与校验器**

```python
class Phase(BaseModel):
    title: str
    objective: str
    hours: int
    tasks: list[str]
    checkpoint: str

class LearningPath(BaseModel):
    title: str
    phases: list[Phase]

def validate_path(path: LearningPath, hours_per_week: int) -> str | None:
    if len(path.phases) != 3:
        return "学习路径必须包含三个阶段"
    return None
```

- [x] **Step 4: 运行测试确认通过**

Run: `cd learning_path_agent && pytest tests/test_validator.py -q`

Expected: `1 passed`。

### Task 2: 实现多 Agent 协调流程与 mock 模式

**Files:**
- Create: `learning_path_agent/tests/test_agents.py`
- Create: `learning_path_agent/app/agents.py`

- [x] **Step 1: 写出失败测试**

```python
from app.agents import Coordinator
from app.schemas import LearningRequest


def test_mock_coordinator_returns_trace_for_two_subagents():
    result = Coordinator(mode="mock").build(LearningRequest(goal="Python", level="零基础", hours_per_week=6, preference="项目"))
    assert result.trace == ["profile_analyst", "path_planner", "path_validator"]
    assert len(result.path.phases) == 3
```

- [x] **Step 2: 运行测试确认失败**

Run: `cd learning_path_agent && pytest tests/test_agents.py -q`

Expected: FAIL，原因是 `Coordinator` 未定义。

- [x] **Step 3: 实现协调器与两类子智能体**

```python
class Coordinator:
    def build(self, request: LearningRequest) -> LearningResponse:
        profile = self.profile_analyst.analyse(request)
        path = self.path_planner.plan(profile)
        error = validate_path(path, request.hours_per_week)
        if error:
            raise ValueError(error)
        return LearningResponse(profile=profile, path=path, trace=["profile_analyst", "path_planner", "path_validator"])
```

mock 分支返回确定性画像和三阶段路径；OpenAI 分支通过 SDK 让诊断和规划分别进行两次结构化 JSON 调用，并将结果用 Pydantic 校验。

- [x] **Step 4: 运行测试确认通过**

Run: `cd learning_path_agent && pytest tests/test_agents.py -q`

Expected: `1 passed`。

### Task 3: 暴露 localhost 页面与 API

**Files:**
- Create: `learning_path_agent/tests/test_api.py`
- Create: `learning_path_agent/app/main.py`
- Create: `learning_path_agent/app/static/index.html`

- [x] **Step 1: 写出失败接口测试**

```python
from fastapi.testclient import TestClient
from app.main import app


def test_learning_path_endpoint_returns_agent_trace(monkeypatch):
    monkeypatch.setenv("AGENT_MODE", "mock")
    response = TestClient(app).post("/api/learning-path", json={"goal": "Python", "level": "零基础", "hours_per_week": 6, "preference": "项目"})
    assert response.status_code == 200
    assert response.json()["trace"][-1] == "path_validator"
```

- [x] **Step 2: 运行测试确认失败**

Run: `cd learning_path_agent && pytest tests/test_api.py -q`

Expected: FAIL，原因是 `app.main` 尚不存在。

- [x] **Step 3: 实现路由和单页表单**

```python
@app.post("/api/learning-path", response_model=LearningResponse)
def create_learning_path(request: LearningRequest) -> LearningResponse:
    return Coordinator(mode=os.getenv("AGENT_MODE", "mock")).build(request)
```

页面提交 JSON 到该路由，成功后渲染画像、三个阶段与调用痕迹；失败时显示接口错误文本。

- [x] **Step 4: 运行接口测试确认通过**

Run: `cd learning_path_agent && pytest tests/test_api.py -q`

Expected: `1 passed`。

### Task 4: 添加可运行配置、两组演示与完整验证

**Files:**
- Create: `learning_path_agent/.env.example`
- Create: `learning_path_agent/requirements.txt`
- Create: `learning_path_agent/README.md`
- Create: `learning_path_agent/tests/test_examples.py`

- [x] **Step 1: 写出演示输入测试**

```python
@pytest.mark.parametrize("goal,level,hours,preference", [
    ("8 周入门 Python", "零基础", 6, "项目实践"),
    ("机器学习入门", "有 Python 基础", 4, "理论与练习结合"),
])
def test_two_required_experiment_examples(goal, level, hours, preference):
    result = Coordinator(mode="mock").build(LearningRequest(goal=goal, level=level, hours_per_week=hours, preference=preference))
    assert len(result.path.phases) == 3
```

- [x] **Step 2: 运行测试确认失败**

Run: `cd learning_path_agent && pytest tests/test_examples.py -q`

Expected: FAIL，因为测试文件尚不存在。

- [x] **Step 3: 补齐运行文档和环境样例**

`.env.example` 应仅含占位值；README 应给出虚拟环境、安装依赖、mock 启动、OpenAI 启动、访问 localhost 与两组演示输入。不得写入真实密钥。

- [x] **Step 4: 运行全量验证**

Run: `cd learning_path_agent && pytest -q`

Expected: 所有测试通过。

- [x] **Step 5: 手工启动并验证页面**

Run: `cd learning_path_agent && uvicorn app.main:app --host 127.0.0.1 --port 8000`

Expected: 打开 `http://127.0.0.1:8000` 可提交两组演示输入并展示三阶段路径与 Agent 调用痕迹。
