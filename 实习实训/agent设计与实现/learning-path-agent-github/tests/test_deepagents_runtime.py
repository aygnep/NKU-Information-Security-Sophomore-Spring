import deepagents
import langchain_openai

from app.agents import Coordinator
from app.schemas import AgentPlanOutput, LearnerProfile, LearningPath, LearningRequest, Phase


def test_real_mode_builds_deepagent_with_two_subagents_and_four_tools(monkeypatch):
    captured = {}
    structured = AgentPlanOutput(
        profile=LearnerProfile(
            starting_point="零基础",
            schedule="每周 6 小时",
            preference="项目实践",
            risks=["需持续练习"],
        ),
        path=LearningPath(
            title="Python 学习路径",
            phases=[
                Phase(
                    title=f"阶段 {index}",
                    objective="达成阶段目标",
                    hours=8,
                    tasks=["完成任务"],
                    checkpoint="展示产物",
                )
                for index in range(1, 4)
            ],
        ),
        decision_summary=["先诊断再规划"],
    )

    class FakeGraph:
        def invoke(self, inputs, config):
            captured["inputs"] = inputs
            captured["config"] = config
            return {"structured_response": structured.model_dump(), "messages": []}

    def fake_create_deep_agent(**kwargs):
        captured.update(kwargs)
        return FakeGraph()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(deepagents, "create_deep_agent", fake_create_deep_agent)
    def fake_chat_openai(**kwargs):
        captured["model_kwargs"] = kwargs
        return object()

    monkeypatch.setattr(langchain_openai, "ChatOpenAI", fake_chat_openai)
    request = LearningRequest(
        goal="Python",
        level="零基础",
        hours_per_week=6,
        duration_weeks=4,
        preference="项目实践",
        learner_id="deep-student",
        conversation_id="deep-session",
    )

    result = Coordinator(mode="deepagents").build(request)

    assert [agent["name"] for agent in captured["subagents"]] == ["profile-analyst", "path-planner"]
    assert [tool.name for tool in captured["tools"]] == [
        "recall_learner_memory",
        "calculate_time_budget",
        "validate_learning_path",
        "remember_learning_session",
    ]
    assert captured["response_format"] is AgentPlanOutput
    assert captured["config"]["configurable"]["thread_id"] == "deep-session"
    assert captured["config"]["recursion_limit"] == 40
    assert captured["model_kwargs"]["timeout"] == 60
    assert captured["model_kwargs"]["max_retries"] == 1
    assert result.mode == "deepagents"
    assert result.framework == "DeepAgents"
