from pydantic import BaseModel


class ChatRequest(BaseModel):
    user_id: str
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    session_id: str


class MemoryEntry(BaseModel):
    id: str
    memory: str
    metadata: dict | None = None


class UserMemoryResponse(BaseModel):
    user_id: str
    memories: list[MemoryEntry]


class DeleteMemoryResponse(BaseModel):
    status: str
    memory_id: str
