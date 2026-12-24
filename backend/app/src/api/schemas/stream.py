from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class StreamEventType(StrEnum):
    START = "start"
    STATUS = "status"
    TOKEN = "token"
    DONE = "done"
    ERROR = "error"


class StreamEvent(BaseModel):
    event: StreamEventType
    thread_id: UUID
    data: dict[str, Any]
