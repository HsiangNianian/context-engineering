"""Environment-backed runtime configuration."""

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """OpenAI configuration loaded from environment variables or ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-5.6", validation_alias="OPENAI_MODEL", min_length=1)
    openai_base_url: str | None = Field(default=None, validation_alias="OPENAI_BASEURL")

    @field_validator("openai_base_url", mode="before")
    @classmethod
    def normalise_base_url(cls, value: object) -> object:
        """Treat an empty override as absent and trim accidental whitespace."""

        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    def require_api_key(self) -> str:
        """Return the API key or fail with an actionable configuration error."""

        if self.openai_api_key is None:
            raise ValueError("OPENAI_API_KEY is required for the ask command")
        return self.openai_api_key.get_secret_value()
