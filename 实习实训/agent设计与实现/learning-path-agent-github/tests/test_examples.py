import pytest

from app.agents import Coordinator
from app.schemas import LearningRequest


@pytest.mark.parametrize(
    ("goal", "level", "hours", "weeks", "preference", "expected_keyword"),
    [
        ("8 周入门 Python", "零基础", 6, 8, "项目实践", "语法"),
        ("机器学习入门", "有 Python 基础", 4, 8, "理论与练习结合", "评估"),
    ],
)
def test_two_required_experiment_examples(goal, level, hours, weeks, preference, expected_keyword):
    result = Coordinator(mode="mock").build(
        LearningRequest(
            goal=goal,
            level=level,
            hours_per_week=hours,
            duration_weeks=weeks,
            preference=preference,
            learner_id=f"student-{hours}",
            conversation_id=f"session-{hours}",
        )
    )

    assert result.mode == "mock"
    assert len(result.path.phases) == 3
    if goal.replace(" ", "").startswith(f"{weeks}周"):
        assert result.path.title == f"{goal}学习路径"
    else:
        assert result.path.title == f"{weeks} 周·{goal}学习路径"
    assert expected_keyword in result.path.phases[0].title
    assert sum(phase.hours for phase in result.path.phases) == hours * weeks
