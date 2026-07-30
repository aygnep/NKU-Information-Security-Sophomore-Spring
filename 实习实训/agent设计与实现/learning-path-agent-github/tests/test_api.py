from fastapi.testclient import TestClient

from app.main import app


def test_learning_path_endpoint_returns_agent_trace(monkeypatch):
    monkeypatch.setenv("AGENT_MODE", "mock")

    response = TestClient(app).post(
        "/api/learning-path",
        json={
            "goal": "Python",
            "level": "零基础",
            "hours_per_week": 6,
            "duration_weeks": 8,
            "preference": "项目",
            "learner_id": "api-student",
            "conversation_id": "api-session",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert "validate_learning_path" in payload["trace"]
    assert any(event["kind"] == "subagent" for event in payload["events"])
    assert payload["memory"]["conversation_count"] == 1


def test_learning_path_endpoint_rejects_invalid_time_budget():
    response = TestClient(app).post(
        "/api/learning-path",
        json={
            "goal": "Python",
            "level": "零基础",
            "hours_per_week": 0,
            "preference": "项目",
        },
    )

    assert response.status_code == 422


def test_memory_endpoint_returns_saved_profile(monkeypatch):
    monkeypatch.setenv("AGENT_MODE", "mock")
    client = TestClient(app)
    client.post(
        "/api/learning-path",
        json={
            "goal": "Python",
            "level": "零基础",
            "hours_per_week": 6,
            "duration_weeks": 4,
            "preference": "项目",
            "learner_id": "memory-api-student",
            "conversation_id": "memory-api-session",
        },
    )

    response = client.get("/api/memory/memory-api-student")

    assert response.status_code == 200
    assert response.json()["remembered_goals"] == ["Python"]
