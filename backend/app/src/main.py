from fastapi import FastAPI

from src.api.routes.chat import router as chat_router
from src.core.config import settings

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

app.include_router(chat_router, prefix="/api/v1")
