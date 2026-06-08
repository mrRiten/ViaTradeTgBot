from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str
    asp_api_url: str
    service_password: str

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    timezone: str = "Europe/Moscow"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()  # type: ignore