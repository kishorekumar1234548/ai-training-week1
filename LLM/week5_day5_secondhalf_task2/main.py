from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from collections import defaultdict
from typing import Optional
import asyncio
import time

app = FastAPI(
    title="Week 5 Day 5 Task 2",
    version="1.0.0"
)

API_KEY = "test-secret-key"
RATE_LIMIT = 5
WINDOW_SECONDS = 60

sessions = defaultdict(list)
requests = defaultdict(list)


class ChatRequest(BaseModel):
    session_id: str
    message: str


def verify_api_key(
    x_api_key: Optional[str] = Header(None)
):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )
    return x_api_key


def check_rate_limit(api_key: str):
    now = time.time()

    requests[api_key] = [
        t for t in requests[api_key]
        if now - t < WINDOW_SECONDS
    ]

    if len(requests[api_key]) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests"
        )

    requests[api_key].append(now)


@app.get("/")
def home():
    return {"message": "Chat API is running"}


@app.post("/sessions")
def create_session(
    api_key: str = Depends(verify_api_key)
):
    import uuid

    session_id = str(uuid.uuid4())
    sessions[session_id] = []

    return {
        "session_id": session_id,
        "message": "Session created successfully"
    }


@app.post("/chat")
def chat(
    data: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    check_rate_limit(api_key)

    if data.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    sessions[data.session_id].append({
        "user": data.message,
        "assistant": "This is a mock AI response."
    })

    return {
        "session_id": data.session_id,
        "reply": "This is a mock AI response."
    }


@app.get("/sessions/{session_id}/history")
def get_history(
    session_id: str,
    api_key: str = Depends(verify_api_key)
):
    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return {
        "session_id": session_id,
        "history": sessions[session_id]
    }


async def mock_stream(message: str):
    response = f"Mock AI response: {message}"

    for word in response.split():
        yield word + " "
        await asyncio.sleep(0.05)


@app.post("/chat/stream")
async def stream_chat(
    data: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    check_rate_limit(api_key)

    if data.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return StreamingResponse(
        mock_stream(data.message),
        media_type="text/plain"
    )


@app.delete("/sessions/{session_id}")
def delete_session(
    session_id: str,
    api_key: str = Depends(verify_api_key)
):
    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    del sessions[session_id]

    return {"message": "Session deleted successfully"}


@app.get("/health")
def health():
    return {"status": "healthy"}