from app.agents import Coordinator
from app.memory import LearnerMemoryRepository
from app.schemas import LearningRequest


def test_mock_coordinator_exposes_subagents_and_tool_chain():
    result = Coordinator(mode="mock").build(
        LearningRequest(
            goal="Python",
            level="零基础",
            hours_per_week=6,
            preference="项目",
            learner_id="student-a",
            conversation_id="session-a",
        )
    )

    assert len(result.path.phases) == 3
    assert {event.kind for event in result.events} >= {"decision", "memory", "subagent", "tool"}
    assert "task(profile-analyst)" in result.trace
    assert "task(path-planner)" in result.trace
    assert "validate_learning_path" in result.trace
    assert result.framework == "DeepAgents workflow mock"


def test_cross_session_memory_is_recalled(tmp_path):
    repository = LearnerMemoryRepository(tmp_path / "memory.sqlite")
    coordinator = Coordinator(mode="mock", memory_repository=repository)
    first = LearningRequest(
        goal="8 周入门 Python",
        level="零基础",
        hours_per_week=6,
        duration_weeks=8,
        preference="项目实践",
        learner_id="same-student",
        conversation_id="session-001",
    )
    second = LearningRequest(
        goal="机器学习入门",
        level="有 Python 基础",
        hours_per_week=4,
        duration_weeks=8,
        preference="理论与练习结合",
        learner_id="same-student",
        conversation_id="session-002",
    )

    first_result = coordinator.build(first)
    second_result = coordinator.build(second)

    assert first_result.memory.conversation_count == 1
    assert second_result.memory.conversation_count == 2
    assert second_result.memory.remembered_goals == ["8 周入门 Python", "机器学习入门"]
    assert any("8 周入门 Python" in task for task in second_result.path.phases[0].tasks)


def test_memory_write_is_idempotent_for_same_conversation(tmp_path):
    repository = LearnerMemoryRepository(tmp_path / "memory.sqlite")
    request = LearningRequest(
        goal="Python",
        level="零基础",
        hours_per_week=3,
        duration_weeks=4,
        preference="动手",
        learner_id="student-idempotent",
        conversation_id="same-session",
    )
    coordinator = Coordinator(mode="mock", memory_repository=repository)

    coordinator.build(request)
    result = coordinator.build(request)

    assert result.memory.conversation_count == 1
