"""由协调智能体调用的本地路径校验工具。"""

from .schemas import LearningPath


def validate_path(path: LearningPath, hours_per_week: int, duration_weeks: int = 4) -> str | None:
    """返回首个可读的校验错误；合格时返回 ``None``。"""
    if len(path.phases) != 3:
        return "学习路径必须包含三个阶段"

    total_hours = 0
    for phase in path.phases:
        if not phase.tasks:
            return f"阶段“{phase.title}”缺少学习任务"
        if not phase.checkpoint.strip():
            return f"阶段“{phase.title}”缺少完成检查点"
        total_hours += phase.hours

    if total_hours > hours_per_week * duration_weeks:
        return f"学习路径总时长超过 {duration_weeks} 周可用学习时间预算"
    return None
