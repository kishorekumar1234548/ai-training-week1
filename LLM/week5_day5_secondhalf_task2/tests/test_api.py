import pytest
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

API_HEADERS = {"x-api-key": main.API_KEY}


@pytest.fixture(autouse=True)
def reset_data():
    main.sessions.clear()
    main.requests.clear()
    yield
    main.sessions.clear()
    main.requests.clear()


def create_session():
    response = client.post(
        "/sessions",
        headers=API_HEADERS
    )
    return response.json()["session_id"]


# 1. Authentication Test
def test_authentication():
    response = client.post("/sessions")
    assert response.status_code == 401

    response = client.post(
        "/sessions",
        headers={"x-api-key": "wrong-key"}
    )
    assert response.status_code == 401


# 2. Session Creation Test
def test_create_session():
    response = client.post(
        "/sessions",
        headers=API_HEADERS
    )

    assert response.status_code == 200
    assert "session_id" in response.json()


# 3. Session Isolation Test
def test_session_isolation():
    session1 = create_session()
    session2 = create_session()

    client.post(
        "/chat",
        headers=API_HEADERS,
        json={
            "session_id": session1,
            "message": "Hello"
        }
    )

    history1 = client.get(
        f"/sessions/{session1}/history",
        headers=API_HEADERS
    ).json()

    history2 = client.get(
        f"/sessions/{session2}/history",
        headers=API_HEADERS
    ).json()

    assert len(history1["history"]) == 1
    assert len(history2["history"]) == 0


# 4. Rate Limiting Test
def test_rate_limiting():
    session_id = create_session()

    for i in range(5):
        response = client.post(
            "/chat",
            headers=API_HEADERS,
            json={
                "session_id": session_id,
                "message": f"Message {i}"
            }
        )
        assert response.status_code == 200

    response = client.post(
        "/chat",
        headers=API_HEADERS,
        json={
            "session_id": session_id,
            "message": "Extra message"
        }
    )

    assert response.status_code == 429


# 5. Mocked Streaming Test
def test_streaming_reply():
    session_id = create_session()

    response = client.post(
        "/chat/stream",
        headers=API_HEADERS,
        json={
            "session_id": session_id,
            "message": "Hello"
        }
    )

    assert response.status_code == 200
    assert "Mock AI response: Hello" in response.text


# 6. History Test
def test_history():
    session_id = create_session()

    response = client.get(
        f"/sessions/{session_id}/history",
        headers=API_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["history"] == []


# 7. Delete Session Test
def test_delete_session():
    session_id = create_session()

    response = client.delete(
        f"/sessions/{session_id}",
        headers=API_HEADERS
    )

    assert response.status_code == 200

    response = client.get(
        f"/sessions/{session_id}/history",
        headers=API_HEADERS
    )

    assert response.status_code == 404


# 8. Health Test
def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# 9. Invalid Session Test
def test_invalid_session():
    response = client.post(
        "/chat",
        headers=API_HEADERS,
        json={
            "session_id": "invalid-session",
            "message": "Hello"
        }
    )

    assert response.status_code == 404