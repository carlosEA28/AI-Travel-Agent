from uuid import UUID

from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    thread_id: UUID | None = None
