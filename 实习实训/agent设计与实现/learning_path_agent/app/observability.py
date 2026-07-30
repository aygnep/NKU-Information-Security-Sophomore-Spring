"""面向演示的可审计执行轨迹，不记录或泄露模型私有思维链。"""

from __future__ import annotations

from time import perf_counter

from .schemas import ExecutionEvent


class ExecutionRecorder:
    def __init__(self) -> None:
        self.events: list[ExecutionEvent] = []

    def add(
        self,
        *,
        kind: str,
        actor: str,
        title: str,
        input_summary: str | None = None,
        output_summary: str | None = None,
        tool_name: str | None = None,
        duration_ms: int = 0,
        status: str = "completed",
    ) -> None:
        self.events.append(
            ExecutionEvent(
                sequence=len(self.events) + 1,
                kind=kind,
                actor=actor,
                status=status,
                title=title,
                input_summary=input_summary,
                output_summary=output_summary,
                tool_name=tool_name,
                duration_ms=duration_ms,
            )
        )

    def timed(self) -> float:
        return perf_counter()

    @staticmethod
    def elapsed_ms(started: float) -> int:
        return max(1, round((perf_counter() - started) * 1000))
