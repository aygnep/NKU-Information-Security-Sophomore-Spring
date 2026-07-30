"""学习路径探索智能体的输入、输出与可观测结构。"""

from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


class LearningRequest(BaseModel):
    goal: str = Field(min_length=2, max_length=200)
    level: str = Field(min_length=2, max_length=100)
    hours_per_week: int = Field(ge=1, le=40)
    duration_weeks: int = Field(default=8, ge=1, le=24)
    preference: str = Field(min_length=2, max_length=200)
    learner_id: str = Field(default="demo-learner", min_length=2, max_length=64, pattern=r"^[\w-]+$")
    conversation_id: str = Field(
        default_factory=lambda: f"session-{uuid4().hex[:12]}",
        min_length=2,
        max_length=80,
        pattern=r"^[\w-]+$",
    )
    remember: bool = True

    @model_validator(mode="after")
    def ensure_three_phase_budget(self) -> "LearningRequest":
        if self.hours_per_week * self.duration_weeks < 3:
            raise ValueError("总学习时间至少需要 3 小时，才能分配三个阶段")
        return self


class LearnerProfile(BaseModel):
    starting_point: str
    schedule: str
    preference: str
    risks: list[str]


class Phase(BaseModel):
    title: str = Field(min_length=1)
    objective: str = Field(min_length=1)
    hours: int = Field(gt=0)
    tasks: list[str] = Field(min_length=1)
    checkpoint: str = Field(min_length=1)


class LearningPath(BaseModel):
    title: str = Field(min_length=1)
    phases: list[Phase]


class MemorySnapshot(BaseModel):
    learner_id: str
    recalled: bool = False
    conversation_count: int = 0
    remembered_goals: list[str] = Field(default_factory=list)
    remembered_preferences: list[str] = Field(default_factory=list)
    last_level: str | None = None
    message: str = "尚无历史记忆"


class ExecutionEvent(BaseModel):
    sequence: int
    kind: str
    actor: str
    status: str = "completed"
    title: str
    input_summary: str | None = None
    output_summary: str | None = None
    tool_name: str | None = None
    duration_ms: int = 0


class AgentPlanOutput(BaseModel):
    """DeepAgents 最终结构化输出。"""

    profile: LearnerProfile
    path: LearningPath
    decision_summary: list[str] = Field(min_length=1)


class LearningResponse(BaseModel):
    profile: LearnerProfile
    path: LearningPath
    trace: list[str]
    events: list[ExecutionEvent]
    decision_summary: list[str]
    memory: MemorySnapshot
    mode: str
    framework: str = "DeepAgents"
    run_id: str
    conversation_id: str
    repaired: bool = False
