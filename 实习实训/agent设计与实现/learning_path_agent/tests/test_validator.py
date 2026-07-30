from app.schemas import LearningPath, Phase
from app.validator import validate_path


def test_rejects_a_path_without_three_phases():
    path = LearningPath(
        title="Python",
        phases=[
            Phase(
                title="基础",
                objective="会变量",
                hours=4,
                tasks=["阅读"],
                checkpoint="完成练习",
            )
        ],
    )

    assert "三个阶段" in validate_path(path, hours_per_week=3, duration_weeks=4)


def test_duration_weeks_controls_budget():
    phases = [
        Phase(title=f"阶段 {index}", objective="练习", hours=8, tasks=["任务"], checkpoint="通过")
        for index in range(3)
    ]
    path = LearningPath(title="Python", phases=phases)

    assert validate_path(path, hours_per_week=3, duration_weeks=8) is None
    assert "4 周" in validate_path(path, hours_per_week=3, duration_weeks=4)
