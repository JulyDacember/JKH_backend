from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "dev"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False

    database_url: str = "postgresql+psycopg://postgres:postgre@localhost:5432/zhkh_app"

    jwt_secret: str = "super-secret-change-me"
    jwt_alg: str = "HS256"
    jwt_expire_minutes: int = 120

    ocr_base_url: str = "http://localhost:9000"
    ocr_timeout_seconds: float = 15.0
    ocr_retries: int = 2

    cors_origins: list[str] = ["*"]
    max_ocr_image_bytes: int = 7_000_000


settings = Settings()
