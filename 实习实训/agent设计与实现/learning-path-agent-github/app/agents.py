"""DeepAgents 协调器、专用子智能体、工具链与离线演示运行时。"""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import ExitStack
from pathlib import Path
from typing import Any
from uuid import uuid4

from dotenv import load_dotenv

from .memory import LearnerMemoryRepository
from .observability import ExecutionRecorder
from .schemas import (
    AgentPlanOutput,
    LearnerProfile,
    LearningPath,
    LearningRequest,
    LearningResponse,
    MemorySnapshot,
    Phase,
)
from .validator import validate_path

load_dotenv()


class ProfileAnalyst:
    """离线演示用的画像子智能体；真实模式由 DeepAgents subagent 执行。"""

    def analyse(self, request: LearningRequest, memory: MemorySnapshot) -> LearnerProfile:
        risks = ["避免只看资料不练习", "每周预留一次复盘"]
        if request.hours_per_week <= 3:
            risks.append("每周时间较少，需要优先完成最小闭环")
        if memory.recalled:
            risks.append(f"需与上次“{memory.remembered_goals[-1]}”的进度衔接")
        return LearnerProfile(
            starting_point=f"当前基础：{request.level}",
            schedule=f"每周 {request.hours_per_week} 小时，计划周期 {request.duration_weeks} 周",
            preference=request.preference,
            risks=risks,
        )


class PathPlanner:
    """离线演示用的路径规划子智能体。"""

    def plan(
        self,
        request: LearningRequest,
        profile: LearnerProfile,
        memory: MemorySnapshot,
        repair_message: str | None = None,
    ) -> LearningPath:
        del profile, repair_message
        total_hours = request.hours_per_week * request.duration_weeks
        hours = _split_hours(total_hours)
        phases = _topic_phases(request, hours)
        if memory.recalled and memory.remembered_goals[-1] != request.goal:
            phases[0].tasks.append(f"复用上次“{memory.remembered_goals[-1]}”中已形成的学习方法")
        return LearningPath(title=_path_title(request), phases=phases)


class Coordinator:
    """统一入口：mock 可离线演示，deepagents/openai 调用真实框架。"""

    def __init__(
        self,
        mode: str | None = None,
        memory_repository: LearnerMemoryRepository | None = None,
    ) -> None:
        requested = (mode or os.getenv("AGENT_MODE", "mock")).strip().lower()
        if requested == "openai":
            requested = "deepagents"
        if requested not in {"mock", "deepagents"}:
            raise ValueError("AGENT_MODE 只支持 mock、deepagents（openai 作为兼容别名）")
        self.mode = requested
        self.memory_repository = memory_repository or LearnerMemoryRepository()

    def build(self, request: LearningRequest) -> LearningResponse:
        if self.mode == "deepagents":
            return DeepAgentsCoordinator(self.memory_repository).build(request)
        return MockCoordinator(self.memory_repository).build(request)


class MockCoordinator:
    """无 API Key 时仍展示完整编排语义和可观测轨迹。"""

    def __init__(self, memory_repository: LearnerMemoryRepository) -> None:
        self.memory_repository = memory_repository
        self.profile_analyst = ProfileAnalyst()
        self.path_planner = PathPlanner()

    def build(self, request: LearningRequest) -> LearningResponse:
        recorder = ExecutionRecorder()
        run_id = f"run-{uuid4().hex[:10]}"

        started = recorder.timed()
        memory_before = self.memory_repository.load(request.learner_id)
        recorder.add(
            kind="memory",
            actor="coordinator",
            title="读取跨会话记忆",
            input_summary=f"learner_id={request.learner_id}",
            output_summary=memory_before.message,
            tool_name="recall_learner_memory",
            duration_ms=recorder.elapsed_ms(started),
        )

        decisions = [
            f"先诊断“{request.level}”起点，再在 {request.duration_weeks} 周内分配任务",
            f"将每周 {request.hours_per_week} 小时转换为 {request.hours_per_week * request.duration_weeks} 小时总预算",
            "先由专用子智能体分析和规划，再通过工具校验结构与时长",
        ]
        if memory_before.recalled:
            decisions.append("命中历史记忆，将旧目标和偏好作为衔接信息")
        recorder.add(
            kind="decision",
            actor="coordinator",
            title="生成可公开的决策摘要",
            output_summary="；".join(decisions),
        )

        started = recorder.timed()
        profile = self.profile_analyst.analyse(request, memory_before)
        recorder.add(
            kind="subagent",
            actor="profile-analyst",
            title="委派学习者画像诊断",
            input_summary=f"基础={request.level}，偏好={request.preference}",
            output_summary=f"得到起点、节奏和 {len(profile.risks)} 项风险",
            tool_name="task(profile-analyst)",
            duration_ms=recorder.elapsed_ms(started),
        )

        budget = request.hours_per_week * request.duration_weeks
        recorder.add(
            kind="tool",
            actor="profile-analyst",
            title="计算学习时间预算",
            input_summary=f"{request.hours_per_week} 小时/周 × {request.duration_weeks} 周",
            output_summary=f"总预算 {budget} 小时",
            tool_name="calculate_time_budget",
        )

        started = recorder.timed()
        path = self.path_planner.plan(request, profile, memory_before)
        recorder.add(
            kind="subagent",
            actor="path-planner",
            title="委派三阶段路径规划",
            input_summary=f"目标={request.goal}，总预算={budget} 小时",
            output_summary=f"生成 {len(path.phases)} 个阶段、{sum(len(p.tasks) for p in path.phases)} 项任务",
            tool_name="task(path-planner)",
            duration_ms=recorder.elapsed_ms(started),
        )

        error = validate_path(path, request.hours_per_week, request.duration_weeks)
        repaired = False
        recorder.add(
            kind="tool",
            actor="coordinator",
            title="校验路径结构与时间预算",
            input_summary=f"3 阶段，上限 {budget} 小时",
            output_summary="校验通过" if error is None else error,
            tool_name="validate_learning_path",
            status="completed" if error is None else "needs-repair",
        )
        if error:
            path = self.path_planner.plan(request, profile, memory_before, repair_message=error)
            repaired = True
            error = validate_path(path, request.hours_per_week, request.duration_weeks)
        if error:
            raise ValueError(f"学习路径校验失败：{error}")

        memory_after = self.memory_repository.remember(request)
        recorder.add(
            kind="memory",
            actor="coordinator",
            title="写入跨会话学习记忆",
            input_summary=f"conversation_id={request.conversation_id}",
            output_summary=memory_after.message,
            tool_name="remember_learning_session",
        )
        recorder.add(
            kind="decision",
            actor="coordinator",
            title="整合最终结构化结果",
            output_summary="画像、三阶段路径、工具轨迹和记忆摘要已对齐",
        )
        return _response(
            request=request,
            run_id=run_id,
            profile=profile,
            path=path,
            recorder=recorder,
            decisions=decisions,
            memory=memory_after,
            mode="mock",
            repaired=repaired,
        )


class DeepAgentsCoordinator:
    """使用官方 create_deep_agent、task 子智能体和 LangGraph 持久化的真实运行时。"""

    def __init__(self, memory_repository: LearnerMemoryRepository) -> None:
        self.memory_repository = memory_repository

    def build(self, request: LearningRequest) -> LearningResponse:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("未配置 OPENAI_API_KEY；请改用 AGENT_MODE=mock 或配置密钥")

        from deepagents import create_deep_agent
        from langchain_openai import ChatOpenAI
        from langgraph.checkpoint.sqlite import SqliteSaver

        recorder = ExecutionRecorder()
        run_id = f"run-{uuid4().hex[:10]}"
        memory_before = self.memory_repository.load(request.learner_id)
        tools = _build_deepagent_tools(request, self.memory_repository, recorder)
        model_kwargs: dict[str, Any] = {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "api_key": api_key,
            "temperature": 0.2,
            "use_responses_api": False,
            "timeout": float(os.getenv("OPENAI_TIMEOUT_SECONDS", "60")),
            "max_retries": int(os.getenv("OPENAI_MAX_RETRIES", "1")),
        }
        if base_url := os.getenv("OPENAI_BASE_URL"):
            model_kwargs["base_url"] = base_url
        model = ChatOpenAI(**model_kwargs)

        subagents = [
            {
                "name": "profile-analyst",
                "description": "分析学习者起点、时间、偏好和历史记忆，返回简洁画像。",
                "system_prompt": (
                    "你是学习者画像子智能体。必须先调用 recall_learner_memory，"
                    "再调用 calculate_time_budget。结合当前输入和历史，只返回必要画像。"
                ),
                "tools": [tools[0], tools[1]],
                "response_format": LearnerProfile,
            },
            {
                "name": "path-planner",
                "description": "基于画像和预算制定个性化三阶段路径，并使用校验工具自检。",
                "system_prompt": (
                    "你是路径规划子智能体。生成恰好三阶段的路径，每阶段包含目标、"
                    "正整数小时、具体任务与检查点。必须调用 validate_learning_path 自检。"
                ),
                "tools": [tools[1], tools[2]],
                "response_format": LearningPath,
            },
        ]
        system_prompt = (
            "你是学习路径协调智能体。按顺序完成："
            "1) 调用 recall_learner_memory；2) 用 task 委派 profile-analyst；"
            "3) 用 task 委派 path-planner；4) 调用 validate_learning_path；"
            "5) 调用 remember_learning_session；6) 返回结构化结果。"
            "decision_summary 只写可公开的决策依据，不要输出私有思维链。"
        )
        prompt = _request_prompt(request, memory_before)
        checkpoint_path = Path(os.getenv("CHECKPOINT_DB_PATH", "data/checkpoints.sqlite")).resolve()
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

        with ExitStack() as stack:
            store = stack.enter_context(self.memory_repository.store())
            checkpoint_conn = sqlite3.connect(str(checkpoint_path), check_same_thread=False)
            stack.callback(checkpoint_conn.close)
            checkpointer = SqliteSaver(checkpoint_conn)
            agent = create_deep_agent(
                model=model,
                tools=tools,
                system_prompt=system_prompt,
                subagents=subagents,
                response_format=AgentPlanOutput,
                checkpointer=checkpointer,
                store=store,
                name="learning-path-coordinator",
            )
            try:
                result = agent.invoke(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config={
                        "configurable": {"thread_id": request.conversation_id},
                        "recursion_limit": int(os.getenv("DEEPAGENTS_RECURSION_LIMIT", "40")),
                    },
                )
            except Exception as exc:
                raise RuntimeError(
                    f"DeepAgents 真实模式执行失败（{type(exc).__name__}）；"
                    "请检查模型是否支持工具调用与结构化输出，以及兼容端点的响应状态"
                ) from exc

        output = AgentPlanOutput.model_validate(result.get("structured_response"))
        _record_message_events(result.get("messages", []), recorder)
        memory_after = self.memory_repository.remember(request)
        if not recorder.events:
            recorder.add(
                kind="decision",
                actor="coordinator",
                title="DeepAgents 执行完成",
                output_summary="子智能体、工具链和结构化输出均已返回",
            )
        return _response(
            request=request,
            run_id=run_id,
            profile=output.profile,
            path=output.path,
            recorder=recorder,
            decisions=output.decision_summary,
            memory=memory_after,
            mode="deepagents",
            repaired=False,
        )


def _build_deepagent_tools(
    request: LearningRequest,
    memory_repository: LearnerMemoryRepository,
    recorder: ExecutionRecorder,
) -> list[Any]:
    from langchain_core.tools import tool

    @tool
    def recall_learner_memory() -> str:
        """读取当前学习者在其他会话中保存的目标、偏好和起点。"""
        snapshot = memory_repository.load(request.learner_id)
        recorder.add(
            kind="memory",
            actor="tool",
            title="读取跨会话记忆",
            output_summary=snapshot.message,
            tool_name="recall_learner_memory",
        )
        return snapshot.model_dump_json()

    @tool
    def calculate_time_budget(hours_per_week: int, duration_weeks: int) -> str:
        """计算整个学习周期的总小时与三阶段建议分配。"""
        total = hours_per_week * duration_weeks
        allocation = _split_hours(total)
        recorder.add(
            kind="tool",
            actor="tool",
            title="计算学习时间预算",
            input_summary=f"{hours_per_week} × {duration_weeks}",
            output_summary=f"总预算 {total} 小时，分配 {allocation}",
            tool_name="calculate_time_budget",
        )
        return json.dumps({"total_hours": total, "phase_hours": allocation}, ensure_ascii=False)

    @tool
    def validate_learning_path(path_json: str) -> str:
        """校验学习路径 JSON 的阶段数、任务、检查点和总时长。"""
        try:
            path = LearningPath.model_validate_json(path_json)
            error = validate_path(path, request.hours_per_week, request.duration_weeks)
            result = error or "校验通过"
        except Exception as exc:  # 工具边界需将结构错误返回模型修正
            result = f"JSON 结构无效：{exc}"
        recorder.add(
            kind="tool",
            actor="tool",
            title="校验路径结构与时长",
            output_summary=result,
            tool_name="validate_learning_path",
            status="completed" if result == "校验通过" else "needs-repair",
        )
        return result

    @tool
    def remember_learning_session() -> str:
        """将本次学习目标、基础和偏好持久化，供后续新会话回忆。"""
        snapshot = memory_repository.remember(request)
        recorder.add(
            kind="memory",
            actor="tool",
            title="写入跨会话记忆",
            output_summary=snapshot.message,
            tool_name="remember_learning_session",
        )
        return snapshot.model_dump_json()

    return [recall_learner_memory, calculate_time_budget, validate_learning_path, remember_learning_session]


def _request_prompt(request: LearningRequest, memory: MemorySnapshot) -> str:
    return (
        f"学习者：{request.learner_id}\n会话：{request.conversation_id}\n"
        f"目标：{request.goal}\n当前基础：{request.level}\n"
        f"时间：每周 {request.hours_per_week} 小时，共 {request.duration_weeks} 周\n"
        f"学习偏好：{request.preference}\n"
        f"运行前记忆摘要：{memory.model_dump_json()}\n"
        "请按系统指定的子智能体与工具链生成个性化路径。"
    )


def _record_message_events(messages: list[Any], recorder: ExecutionRecorder) -> None:
    """从 LangChain 消息中提取可公开的工具/委派事件，不读取隐藏推理。"""
    known = {(event.tool_name, event.title) for event in recorder.events}
    for message in messages:
        for call in getattr(message, "tool_calls", []) or []:
            name = call.get("name", "tool")
            args = call.get("args", {})
            if name == "task":
                subagent = args.get("subagent_type") or args.get("agent") or "subagent"
                title = f"委派子智能体：{subagent}"
                tool_name = f"task({subagent})"
                kind = "subagent"
            else:
                title = f"调用工具：{name}"
                tool_name = name
                kind = "tool"
            if (tool_name, title) in known:
                continue
            recorder.add(
                kind=kind,
                actor="deepagents",
                title=title,
                input_summary=_compact_json(args),
                tool_name=tool_name,
            )
            known.add((tool_name, title))


def _compact_json(value: Any, limit: int = 220) -> str:
    text = json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _split_hours(total_hours: int) -> list[int]:
    first = max(1, round(total_hours * 0.3))
    second = max(1, round(total_hours * 0.4))
    third = total_hours - first - second
    if third < 1:
        third = 1
        second = max(1, total_hours - first - third)
    return [first, second, third]


def _path_title(request: LearningRequest) -> str:
    compact_goal = request.goal.replace(" ", "")
    prefix = f"{request.duration_weeks}周"
    if compact_goal.startswith(prefix):
        return f"{request.goal}学习路径"
    return f"{request.duration_weeks} 周·{request.goal}学习路径"


def _topic_phases(request: LearningRequest, hours: list[int]) -> list[Phase]:
    goal = request.goal.lower()
    practice_first = any(word in request.preference for word in ("项目", "实践", "动手"))
    if "python" in goal:
        contents = [
            ("语法与调试基础", ["掌握变量、分支、循环与函数", "用调试器定位 3 类常见错误"]),
            ("数据处理与模块化", ["完成文件读写与异常处理练习", "将脚本拆分为可测试函数"]),
            ("可演示的 Python 小项目", ["完成命令行学习记录工具", "补充测试、README 和复盘"]),
        ]
    elif any(word in goal for word in ("机器学习", "machine learning", "ml")):
        contents = [
            ("数据与评估基础", ["复习 NumPy/Pandas 和数据拆分", "理解过拟合、欠拟合和基本指标"]),
            ("经典模型对比", ["实现线性模型与决策树基线", "用交叉验证记录实验结果"]),
            ("端到端建模小项目", ["完成一份可复现 notebook", "解释特征、错误样本与改进方向"]),
        ]
    else:
        contents = [
            ("建立知识地图", ["列出核心概念与先修关系", "完成两个最小练习"]),
            ("递进练习与反馈", ["完成三个递进任务", "记录错误、原因和修复方法"]),
            ("成果项目与复盘", ["完成一个可演示的最小项目", "输出成果说明与下一轮计划"]),
        ]
    if practice_first:
        contents[0][1].append("每周用一个可运行产物验证学习结果")
    return [
        Phase(
            title=f"阶段 {index + 1}：{title}",
            objective=title,
            hours=hours[index],
            tasks=tasks,
            checkpoint=f"能展示本阶段产物，并解释完成与未完成项。",
        )
        for index, (title, tasks) in enumerate(contents)
    ]


def _response(
    *,
    request: LearningRequest,
    run_id: str,
    profile: LearnerProfile,
    path: LearningPath,
    recorder: ExecutionRecorder,
    decisions: list[str],
    memory: MemorySnapshot,
    mode: str,
    repaired: bool,
) -> LearningResponse:
    trace = [event.tool_name or event.actor for event in recorder.events]
    return LearningResponse(
        profile=profile,
        path=path,
        trace=trace,
        events=recorder.events,
        decision_summary=decisions,
        memory=memory,
        mode=mode,
        framework="DeepAgents" if mode == "deepagents" else "DeepAgents workflow mock",
        run_id=run_id,
        conversation_id=request.conversation_id,
        repaired=repaired,
    )
