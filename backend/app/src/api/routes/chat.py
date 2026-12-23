from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.dependencies import get_chat_service
from src.api.schemas.chat import ChatRequest, ChatResponse
from src.api.services.ChatService import ChatService

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a message to the travel assistant",
)
async def send_message(
    request: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> ChatResponse:
    """Process a user message through the travel planning workflow."""
    return await service.send_message(request)
