"""API tests, using the FastAPI test client."""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["labelled_utterances"] == 160
    assert body["classes"] == ["decision", "action", "question", "info"]


def test_analyze_endpoint():
    resp = client.post(
        "/api/analyze",
        json={
            "transcript": (
                "Sara: We will ship the new checkout flow on Tuesday.\n"
                "James: Sara, can you send the contract by Friday?\n"
                "James: How long will the migration take?\n"
            ),
            "meeting_date": "2026-12-09",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["utterances"] == 3
    assert body["stats"]["decisions"] >= 1
    assert body["stats"]["actions"] >= 1
    assert body["stats"]["questions"] >= 1


def test_analyze_rejects_bad_backend():
    resp = client.post(
        "/api/analyze",
        json={"transcript": "Sara: hello.", "backend": "gpt"},
    )
    assert resp.status_code == 400


def test_analyze_rejects_empty_transcript():
    resp = client.post("/api/analyze", json={"transcript": ""})
    assert resp.status_code == 422


def test_demo_endpoint():
    resp = client.get("/api/demo")
    assert resp.status_code == 200
    body = resp.json()
    assert body["demo"] is True
    assert body["utterances"] == 30
    assert body["stats"]["actions"] >= 8
    assert len(body["summary"]) == 5
