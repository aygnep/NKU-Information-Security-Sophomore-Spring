"""localhost 学习路径探索智能体入口。"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .agents import Coordinator
from .memory import LearnerMemoryRepository
from .schemas import LearningRequest, LearningResponse, MemorySnapshot

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="学习路径探索智能体", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/learning-path", response_model=LearningResponse)
def create_learning_path(request: LearningRequest) -> LearningResponse:
    try:
        return Coordinator().build(request)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/api/memory/{learner_id}", response_model=MemorySnapshot)
def get_learner_memory(learner_id: str) -> MemorySnapshot:
    """查看指定学习者的跨会话记忆摘要，用于课堂演示。"""
    return LearnerMemoryRepository().load(learner_id)
