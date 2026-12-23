from pydantic import BaseModel, Field
from typing import Optional


class SessionCreate(BaseModel):
    title: Optional[str] = Field(default="New Chat", max_length=200)


class SessionResponse(BaseModel):
    id: int
    title: Optional[str] = None


class MessageCreate(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1)


class MessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    tokens: int = 0


class ChatResponse(BaseModel):
    session_id: int
    message: str
    history: list[MessageResponse]