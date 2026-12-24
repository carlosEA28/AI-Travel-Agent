from src.api.schemas.stream import StreamEvent


def encode_sse(event: StreamEvent) -> bytes:
    """Encode a complete chat event as one UTF-8 server-sent event."""
    return f"event: {event.event.value}\ndata: {event.model_dump_json()}\n\n".encode()
