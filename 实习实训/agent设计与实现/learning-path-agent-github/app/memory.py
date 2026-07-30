"""SQLite 长期记忆：同一学习者可在不同会话中复用偏好与历史目标。"""

from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterator

from langgraph.store.sqlite import SqliteStore

from .schemas import LearningRequest, MemorySnapshot


class LearnerMemoryRepository:
    """使用 LangGraph SQLite Store 实现可持久、按学习者隔离的记忆。"""

    def __init__(self, db_path: str | Path | None = None) -> None:
        configured = db_path or os.getenv("MEMORY_DB_PATH", "data/learning_memory.sqlite")
        self.db_path = Path(configured).expanduser().resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def store(self) -> Iterator[SqliteStore]:
        with SqliteStore.from_conn_string(str(self.db_path)) as store:
            store.setup()
            yield store

    @staticmethod
    def _profile_namespace(learner_id: str) -> tuple[str, ...]:
        return ("learning-path-agent", "learners", learner_id)

    @staticmethod
    def _session_namespace(learner_id: str) -> tuple[str, ...]:
        return ("learning-path-agent", "sessions", learner_id)

    def load(self, learner_id: str) -> MemorySnapshot:
        with self.store() as store:
            item = store.get(self._profile_namespace(learner_id), "profile")
        if item is None:
            return MemorySnapshot(learner_id=learner_id)
        value = item.value
        count = int(value.get("conversation_count", 0))
        return MemorySnapshot(
            learner_id=learner_id,
            recalled=count > 0,
            conversation_count=count,
            remembered_goals=list(value.get("goals", [])),
            remembered_preferences=list(value.get("preferences", [])),
            last_level=value.get("last_level"),
            message=f"已命中 {count} 次历史学习记录" if count else "尚无历史记忆",
        )

    def remember(self, request: LearningRequest) -> MemorySnapshot:
        """按 conversation_id 幂等写入，避免模型工具与收尾保底重复计数。"""
        if not request.remember:
            snapshot = self.load(request.learner_id)
            return snapshot.model_copy(update={"message": "本次已选择不写入长期记忆"})

        with self.store() as store:
            session_namespace = self._session_namespace(request.learner_id)
            if store.get(session_namespace, request.conversation_id) is not None:
                return self.load(request.learner_id)

            profile_namespace = self._profile_namespace(request.learner_id)
            current_item = store.get(profile_namespace, "profile")
            current = dict(current_item.value) if current_item else {}
            goals = _append_unique(list(current.get("goals", [])), request.goal)
            preferences = _append_unique(list(current.get("preferences", [])), request.preference)
            count = int(current.get("conversation_count", 0)) + 1
            now = datetime.now(UTC).isoformat()
            profile = {
                "conversation_count": count,
                "goals": goals[-5:],
                "preferences": preferences[-5:],
                "last_level": request.level,
                "updated_at": now,
            }
            store.put(profile_namespace, "profile", profile)
            store.put(
                session_namespace,
                request.conversation_id,
                {
                    "goal": request.goal,
                    "level": request.level,
                    "preference": request.preference,
                    "duration_weeks": request.duration_weeks,
                    "created_at": now,
                },
            )

        return MemorySnapshot(
            learner_id=request.learner_id,
            recalled=True,
            conversation_count=count,
            remembered_goals=goals[-5:],
            remembered_preferences=preferences[-5:],
            last_level=request.level,
            message=f"已保存本次会话，累计 {count} 次学习记录",
        )


def _append_unique(values: list[str], value: str) -> list[str]:
    return [item for item in values if item != value] + [value]
