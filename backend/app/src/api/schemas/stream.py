from enum import StrEnum
from typing import Any, Self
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

    @classmethod
    def error(cls, thread_id: UUID) -> Self:
        """Return the public error payload without provider or exception details."""
        return cls(
            event=StreamEventType.ERROR,
            thread_id=thread_id,
            data={"message": "Unable to complete the chat response."},
        )
