from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "BharatVaani"
    app_version: str = "0.1.0"
    environment: str = "dev"

    translation_provider: str = "gemini"
    gemini_api_key: str
    gemini_model: str = "gemini-3.6-flash"

    redis_url: str = "redis://redis:6379/0"

    database_url: str = (
        "postgresql+asyncpg://"
        "bharatvaani:password@postgres:5432/bharatvaani"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
