from functools import lru_cache

from langchain_core.language_models.chat_models import BaseChatModel

from src.core.config import settings
from langchain_openai import ChatOpenAI

@lru_cache(maxsize=1)
def get_llm() ->BaseChatModel:
        model = ChatOpenAI(
            api_key= settings.openai_api_key,
            model= settings.openai_model,
            temperature= settings.openai_temperature,
            timeout= settings.openai_timeout,
            max_retries= settings.openai_max_retries
        )

        return model
