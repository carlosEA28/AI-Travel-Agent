from typing import Literal

from dotenv import load_dotenv
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "AI Travel Agent"
    app_env: Literal["development", "testing", "production"] = "development"
    debug: bool = False

    # OpenAI
    openai_api_key: SecretStr = Field(min_length=1)
    openai_model: str = Field(min_length=1)
    openai_timeout: float = Field(30.0)
    openai_temperature: float = Field(1)
    openai_max_retries: int = Field(3)

    # LiveKit credentials are required only when starting the voice worker.
    livekit_url: SecretStr | None = None
    livekit_api_key: SecretStr | None = None
    livekit_api_secret: SecretStr | None = None


# BaseSettings supplies required fields from the environment at runtime.
settings = Settings()  # pyright: ignore[reportCallIssue]
