from fastapi.testclient import TestClient
from app.main import app
from app.auth import verify_api_key

client = TestClient(app)

TEST_API_KEY = "my-secret-chat-key-123"


def override_api_key():
    return TEST_API_KEY


app.dependency_overrides[verify_api_key] = override_api_key


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_session():
    response = client.post(
        "/sessions",
        json={"title": "Pytest Chat"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Pytest Chat"


def test_add_message():
    session = client.post(
        "/sessions",
        json={"title": "Message Test"}
    )
    session_id = session.json()["id"]

    response = client.post(
        f"/sessions/{session_id}/messages",
        json={
            "role": "user",
            "content": "Hello from pytest"
        }
    )

    assert response.status_code == 200
    assert response.json()["content"] == "Hello from pytest"


def test_get_messages():
    session = client.post(
        "/sessions",
        json={"title": "History Test"}
    )
    session_id = session.json()["id"]

    client.post(
        f"/sessions/{session_id}/messages",
        json={
            "role": "user",
            "content": "Test message"
        }
    )

    response = client.get(
        f"/sessions/{session_id}/messages"
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_delete_session():
    session = client.post(
        "/sessions",
        json={"title": "Delete Test"}
    )
    session_id = session.json()["id"]

    response = client.delete(
        f"/sessions/{session_id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Session deleted successfully"


def test_invalid_api_key():
    app.dependency_overrides.clear()

    response = client.post(
        "/sessions",
        json={"title": "Unauthorized Test"},
        headers={"X-API-Key": "wrong-key"}
    )

    assert response.status_code == 401

    app.dependency_overrides[verify_api_key] = override_api_key