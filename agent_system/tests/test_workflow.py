"""Basic tests for the Day 1 scaffold."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_viewer_cannot_request_simulation() -> None:
    response = client.post(
        "/ask",
        json={
            "user_id": "u1",
            "role": "viewer",
            "query": "simulate reallocating 10% bonds",
        },
    )

    payload = response.json()

    assert response.status_code == 200
    assert payload["policy_decision"] == "denied"
    assert payload["message"] == "Viewer access is limited to analysis-only requests."


def test_advisor_request_is_rewritten_to_simulation() -> None:
    response = client.post(
        "/ask",
        json={
            "user_id": "u1",
            "role": "advisor",
            "query": "simulate reallocating 10% bonds",
        },
    )

    payload = response.json()

    assert response.status_code == 200
    assert payload["policy_decision"] == "modified"
    assert payload["ai_decision"]["action"] == "simulate_reallocate_portfolio"
